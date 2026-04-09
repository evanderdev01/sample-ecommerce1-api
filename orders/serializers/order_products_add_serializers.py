from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

import time
from orders.models.orders_models import OrderPayment, OrderProduct, Order
from orders.serializers.exchange_serializers import ExchangeOrderProductSerializer
from orders.serializers.orders_serializers import OrderProductRequestSerializer
from products.models.products_models import Product
from utils.base_serializer import BaseSerializer


class AddOrderProductSerializer(BaseSerializer):
    order_id = serializers.CharField(source='ono', help_text="Order id")
    order_status = serializers.CharField(help_text="Order status")
    products = OrderProductRequestSerializer(write_only=True, many=True, required=True, help_text="Order product")
    check_pno = ExchangeOrderProductSerializer(many=True, required=False, allow_null=True, help_text="Product number")
    reason = serializers.CharField(help_text="Reason")
    comment = serializers.CharField(required=False, allow_null=True, allow_blank=True, help_text="Comment")
    to_status = serializers.CharField(required=False, allow_null=True, allow_blank=True, help_text="To status")
    bank = serializers.CharField(required=False, allow_blank=True, allow_null=True, help_text="Bank")
    bank_name = serializers.CharField(required=False, allow_blank=True, allow_null=True, help_text="Bank holder")
    bank_account = serializers.CharField(required=False, allow_blank=True, allow_null=True, help_text="Bank account")

    @staticmethod
    def validate_order_id(order_id):
        if not Order.objects.filter(ono=order_id).exists():
            raise serializers.ValidationError('[order_id] is not found. (parameter.order_id)')
        return order_id

    @staticmethod
    def validate_order_status(order_status):
        if order_status not in ('PLACE', 'PAY_WAITING', 'PAYED'):
            raise serializers.ValidationError('[status] is invalid. (parameter.status)')
        return order_status

    def validate(self, data):
        to_status = data.get('to_status', '')
        if to_status in ('EXCHANGE_COLLECTING', 'EXCHANGE_DONE'):
            if not data.get('check_pno'):
                raise serializers.ValidationError('[check_pno] is a required field. (parameter.check_pno)')
        return data

    def handle_exchange(self, validated_data):
        order_id = validated_data.get('ono')
        order = Order.objects.get(ono=order_id)
        status = validated_data.get('order_status', '')

        products = validated_data.get('products', [])
        product_numbers = [product.get('pno') for product in products]

        check_pno = validated_data.get('check_pno', [])
        check_product_numbers = [product.get('no') for product in check_pno]

        check_products = Product.objects.only('no', 'prd_type', 'name', 'sell_prc').filter(
            no__in=check_product_numbers).values('no', 'prd_type', 'name', 'sell_prc')

        check_products = {prd.get('no'): prd for prd in check_products}

        status_info = OrderProduct.objects.only('status').filter(
            pno__in=product_numbers, ono=self.instance.ono).values_list('status', flat=True)

        for stt in status_info:
            if stt not in ('PAY_WAITING', 'PAYED' 'PLACE', 'EXCHANGE_REQUEST', 'EXCHANGE_COLLECTING',
                           'EXCHANGE_COLLECT_DONE') or stt == status:
                raise serializers.ValidationError(
                    {'to_status': '[to_status] is invalid. (parameter.to_status)'})

        OrderProduct.objects.filter(ono=order_id, pno__in=product_numbers).update(
            status=status, claim_status=status
        )

        new_order_products = []

        for product in validated_data.get('check_pno'):
            total_prc = products[product.get('no')].get('sell_prc', 0) * product.get('buy_ea')
            new_order_products.append(OrderProduct(
                ono=order.ono,
                pno=product.get('no'),
                buy_ea=product.get('buy_ea'),
                prd_dlv_prc=product.get('prd_dlv_prc', 0),
                total_milage=product.get('total_milage', 0),
                status=validated_data.get('prd_exchange_status'),
                pay_status=validated_data.get('prd_exchange_status'),
                dlv_status='STANDBY',
                claim_status='',
                prd_type='1',
                stat='1',
                ostat=0,
                decide_status='DECIDED_NOT_YET',
                name=check_products[product.get('no')].get('name', ''),
                sell_prc=check_products[product.get('no')].get('sell_prc', 0),
                total_prc=total_prc,
                milage=0,
                event_milage=0,
                member_milage=product.get('member_milage', 0),
                complex_no=0,
                repay_prc=0,
                repay_milage=0,
                repay_date=0,
                repay_prd_dlv_prc=0,
                anx_no=0,
                dlv_hold='N',
                dlv_hold_order=0,
                checkout_ono='',
                sale0=0,
                sale1=0,
                sale2=0,
                sale3=0,
                sale4=0,
                sale5=0,
                sale6=0,
                sale7=0,
                sale8=0,
                sale9=0,
                r_name=order.addressee_name,
                r_zip=order.addressee_zip,
                r_addr1=order.addressee_addr1,
                r_addr2=order.addressee_addr2,
                r_phone=order.addressee_phone,
                r_cell=order.addressee_cell,
                r_message=order.dlv_memo if order.dlv_memo is not None else '',
                del_stat=1,
                print=0,
                addr_changed='N',
                talkstore_ono=0,
                talkstore_deliveryamount=0,
                external_last_chg=0,
                partner_no=0,
                fee_rate=0,
                fee_prc=0,
                dlv_type=0,
                cpn_rate=0,
                cpn_fee=0,
                account_idx=0,
                prdcpn_no='',
                set_pno=0,
                set_idx=0,
                no_cpn='N',
                date1=timezone.datetime.utcfromtimestamp(0),
                date2=timezone.datetime.utcfromtimestamp(0),
                date3=timezone.datetime.utcfromtimestamp(0),
                date4=timezone.datetime.utcfromtimestamp(0),
                date5=timezone.datetime.utcfromtimestamp(0),
                date6=timezone.datetime.utcfromtimestamp(0),
            ))

        OrderPayment.objects.create(
            ono=order_id,
            pno='@' + '@'.join(str(prd) for prd in check_products.keys()) + '@',
            pno2='@' + '@'.join(str(prd) for prd in product_numbers) + '@',
            pay_type=6,
            amount=-validated_data.get('amount'),
            dlv_prc=0.0,
            add_dlv_prc=0.0,
            ex_dlv_type=1,
            ex_dlv_prc=0.0,
            emoney_prc=0.0,
            milage_prc=0.0,
            repay_emoney=0.0,
            repay_milage=0.0,
            cpn_no=0,
            type=1,
            stat=2,

            reason=validated_data.get('reason'),
            comment=validated_data.get('comment', ''),
            bank=validated_data.get('bank', ''),
            bank_name=validated_data.get('bank_name', ''),
            bank_account=validated_data.get('bank_account', ''),
            reg_id='admin',
            reg_date=timezone.now().timestamp(),
            confirm_id='',
            confirm_date=0,
            ccno=0,
        )

        return order_id

    @staticmethod
    def handle_add_order_products(validated_data):
        order = Order.objects.get(ono=validated_data.get('ono'))
        products = Product.objects.only('no', 'prd_type', 'name', 'sell_prc').filter(
            no__in=[product.get('no', None) for product in validated_data.get('products')]
        ).values('no', 'prd_type', 'name', 'sell_prc')

        products = {product.get('no'): product for product in products}

        order_products = []

        order_total_prc = order.total_prc

        for product in validated_data.get('products'):
            total_prc = products[product.get('no')].get('sell_prc', 0) * product.get('buy_ea')
            order_total_prc += total_prc
            order_products.append(OrderProduct(
                ono=validated_data.get('ono'),
                pno=product.get('no'),
                buy_ea=product.get('buy_ea'),
                prd_dlv_prc=product.get('prd_dlv_prc', 0),
                total_milage=product.get('total_milage', 0),
                status='PAY_WAITING',
                pay_status='PAY_WAITING',
                dlv_status='STANDBY',
                claim_status='',
                prd_type='1',
                stat='1',
                ostat=0,
                decide_status='DECIDED_NOT_YET',
                name=products[product.get('no')].get('name', ''),
                sell_prc=products[product.get('no')].get('sell_prc', 0),
                total_prc=total_prc,
                milage=0,
                event_milage=0,
                member_milage=product.get('member_milage', 0),
                complex_no=0,
                repay_prc=0,
                repay_milage=0,
                repay_date=0,
                repay_prd_dlv_prc=0,
                anx_no=0,
                dlv_hold='N',
                dlv_hold_order=0,
                checkout_ono='',
                sale0=0,
                sale1=0,
                sale2=0,
                sale3=0,
                sale4=0,
                sale5=0,
                sale6=0,
                sale7=0,
                sale8=0,
                sale9=0,
                r_name=order.addressee_name,
                r_zip=order.addressee_zip,
                r_addr1=order.addressee_addr1,
                r_addr2=order.addressee_addr2,
                r_phone=order.addressee_phone,
                r_cell=order.addressee_cell,
                r_message=order.dlv_memo if order.dlv_memo is not None else '',
                del_stat=1,
                print=0,
                addr_changed='N',
                talkstore_ono=0,
                talkstore_deliveryamount=0,
                external_last_chg=0,
                partner_no=0,
                fee_rate=0,
                fee_prc=0,
                dlv_type=0,
                cpn_rate=0,
                cpn_fee=0,
                account_idx=0,
                prdcpn_no='',
                set_pno=0,
                set_idx=0,
                no_cpn='N',
                date1=timezone.datetime.utcfromtimestamp(0),
                date2=timezone.datetime.utcfromtimestamp(0),
                date3=timezone.datetime.utcfromtimestamp(0),
                date4=timezone.datetime.utcfromtimestamp(0),
                date5=timezone.datetime.utcfromtimestamp(0),
                date6=timezone.datetime.utcfromtimestamp(0),
            ))

        order.total_prc = order_total_prc + order.dlv_prc if order.dlv_prc else order_total_prc
        order.pay_prc = order_total_prc + order.dlv_prc if order.dlv_prc else order_total_prc
        order.prd_prc = order_total_prc
        order.save()

        OrderPayment.objects.create(
            ono=order.ono,
            pno="@" + "@".join(str(prd) for prd in products.keys()) + "@",
            pno2="@@",
            pay_type=0,
            amount=order.total_prc,
            dlv_prc=order.dlv_prc,
            add_dlv_prc=0,
            ex_dlv_type='',
            ex_dlv_prc=0.0,
            emoney_prc=0,
            milage_prc=0,
            repay_emoney=0,
            repay_milage=0,
            cpn_no=0,
            type=0,
            stat=1,
            reason=validated_data.get('reason'),
            comment=validated_data.get('comment', ''),
            bank='',
            bank_name='',
            bank_account='',
            reg_id='admin',
            reg_date=timezone.now().timestamp(),
            confirm_id='',
            confirm_date=0,
            ccno=0,
        )

        OrderProduct.objects.bulk_create(
            order_products
        )

        return order.ono

    def create(self, validated_data):
        with transaction.atomic():
            to_status = validated_data.get('to_status', '')

            if to_status in ('EXCHANGE_COLLECTING', 'EXCHANGE_DONE'):
                return self.handle_exchange(validated_data)
            else:
                return self.handle_add_order_products(validated_data)



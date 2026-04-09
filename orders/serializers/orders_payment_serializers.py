from rest_framework import serializers

from orders.models.orders_models import OrderPayment
from orders.utils.constant import CONST_PAYMENT_METHOD_ORDER_PAYMENTS, CONST_PAYMENT_METHOD_ORDER_PAYMENTS_REVERSE
from utils.base_serializer import BaseModelSerializer, CustomBooleanField, CustomFloatField


class OrderPaymentSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(read_only=True, default=1, help_text="Shop number")
    order_id = serializers.CharField(read_only=True, source='ono', help_text="Order number")
    change_payment_amount = CustomBooleanField(
        default='N', inpfname='change_payment_amount', help_text="Whether to change the payment amount")
    change_payment_method = CustomBooleanField(
        default='N', inpfname='change_payment_method', help_text="Whether to change the payment method")
    payment_method = serializers.CharField(source='pay_type', help_text="""Payment method
    
cash: bank deposit
card: credit card
icash: virtual transfer
tcash : bank transfer
cell: mobile
deferpay: collect on delivery (COD)
point: points""")
    payment_gateway_failure_message = serializers.CharField(
        default=None, required=False, allow_null=True,
        help_text="error message displayed for PG transaction cancellations")
    admin_additional_amount = CustomFloatField(
        inp_field='admin_additional_amount', required=False, source="amount", help_text="manually input amount")
    initial_estimated_payment_amount = CustomFloatField(
        inp_field='initial_estimated_payment_amount', read_only=True, source='amount',
        help_text="Initial estimated payment amount")
    commission = CustomFloatField(
        inp_field='commission', read_only=True, source='amount', help_text="Commission")
    change_payment_amount_reason = serializers.CharField(
        required=False, source="reason", help_text="Reason for changing the payment amount")

    @staticmethod
    def validate_payment_method(payment_method):
        payment_method = CONST_PAYMENT_METHOD_ORDER_PAYMENTS.get(payment_method, None)
        if not payment_method:
            raise serializers.ValidationError(
                '[payment_method] is invalid (should be cash or daibiki). (parameter.payment_method)')

        return payment_method

    @staticmethod
    def validate_admin_additional_amount(admin_additional_amount):
        if admin_additional_amount > 10_000_000:
            raise serializers.ValidationError(
                '[admin_additional_amount] cannot greater than 10.000.000. (parameter.admin_additional_amount)')

        return admin_additional_amount

    def validate(self, data):
        if data.get('change_payment_method') == 'Y' and not data.get('pay_type'):
            raise serializers.ValidationError(
                {'payment_method': 'payment_method is required when change_payment_method is `T`'}
            )

        if data.get('change_payment_method') == 'N' and data.get('pay_type'):
            raise serializers.ValidationError(
                {'payment_method': 'cannot update [payment_method] when [change_payment_method] is `F`'}
            )

        if data.get('change_payment_amount') == 'Y':
            if not data.get('amount'):
                raise serializers.ValidationError(
                    {'admin_additional_amount': 'admin_additional_amount is required when change_payment_amount is `T`'}
                )

            if not data.get('reason'):
                raise serializers.ValidationError(
                    {'change_payment_amount_reason': 'change_payment_amount_reason is required when '
                                                     'change_payment_amount is `T`'}
                )

        return data

    class Meta:
        model = OrderPayment
        fields = ["shop_no", "order_id", "change_payment_amount", "change_payment_method", "payment_method",
                  "payment_gateway_failure_message", "admin_additional_amount", "admin_additional_amount",
                  "initial_estimated_payment_amount", "commission", "change_payment_amount_reason",]

    def update(self, instance, validated_data):
        amount = validated_data.get('amount', 0)
        instance.pay_type = validated_data.get('pay_type', instance.pay_type)
        instance.amount = amount + instance.amount
        instance.reason = validated_data.get('reason', instance.reason)

        instance.save()

        return {
            'shop_no': 1,
            'order_id': instance.ono,
            'change_payment_amount': 'T' if validated_data.get('change_payment_amount', 'N') == 'Y' else 'F',
            'change_payment_method': 'T' if validated_data.get('change_payment_method', 'N') == 'Y' else 'F',
            'payment_method': CONST_PAYMENT_METHOD_ORDER_PAYMENTS_REVERSE.get(instance.pay_type, 'etc'),
            'payment_gateway_failure_message': None,
            'admin_additional_amount': f"{instance.amount:.2f}" if instance.amount else '0.00',
            'initial_estimated_payment_amount': f"{instance.amount:.2f}" if instance.amount else '0.00',
            'commission': f"{instance.amount:.2f}" if instance.amount else '0.00',
            'change_payment_amount_reason': instance.reason,
        }


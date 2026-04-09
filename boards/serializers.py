from rest_framework import serializers

from boards.models import IntraBoardConfig
from utils.base_serializer import BaseModelSerializer, BaseSerializer


class BoardSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, help_text="Shop Number")
    board_no = serializers.IntegerField(source='no', help_text="board number")
    board_type = serializers.IntegerField(default=1, help_text="""board category

1: administration
2: general
3: resources
4: others
5: product
6: photo gallery
7: My inquiries
11: memo""")
    board_name = serializers.CharField(source='db', help_text="Board name")
    use_additional_board = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, help_text="""whether to add more boards

T: additional board
F: default board""")
    use_board = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, help_text="""whether to use board

T: Use
F: Do not use""")
    use_display = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, help_text="""whether to display

T: Displayed
F: Not displayed""")
    display_order = serializers.IntegerField(required=False, allow_null=True, help_text="Order by")
    attached_file = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, help_text="""whether to use file attachments

T: Use
F: Do not use""")
    attached_file_size_limit = serializers.IntegerField(
        required=False, allow_null=True, help_text="maximum file attachment size (byte)")
    article_display_type = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, help_text="""whether to display posts

A: Display all posts
T: Display only posts with file attachments
F: Display only posts without file attachments""")
    image_display = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, help_text="""whether to display images

T: Use
F: Do not use""")
    image_resize = serializers.IntegerField(
        required=False, allow_null=True, help_text="image width to be resized (in px)")

    class Meta:
        model = IntraBoardConfig
        fields = ['shop_no', 'board_no', 'board_type', 'board_name', 'use_additional_board', 'use_board',
                  'use_display', 'display_order', 'attached_file', 'attached_file_size_limit', 'article_display_type',
                  'image_display', 'image_resize']


class BoardRequestSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(required=False, default=1, help_text="Shop Number")
    fields = serializers.CharField(required=False, help_text='Retrieve boards with fields parameter')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[board fields] is invalid. (parameter.fields)')












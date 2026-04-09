from django.db import models


class IntraBoard(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    db = models.CharField(max_length=20, db_comment='Bulletin board code')
    ref = models.IntegerField()
    step = models.IntegerField()
    level = models.IntegerField()
    member_id = models.CharField(max_length=50, blank=True, null=True)
    name = models.CharField(max_length=50, db_comment='Manager')
    homepage = models.CharField(max_length=100)
    member_no = models.IntegerField(db_comment='Administrator unique number')
    member_level = models.CharField(max_length=2)
    ip = models.CharField(max_length=15, db_comment='IP')
    title = models.CharField(max_length=200, db_comment='Post title')
    content = models.TextField(db_comment='Post content')
    hit = models.SmallIntegerField(db_comment='Views')
    total_comment = models.IntegerField(db_comment='Number of comments')
    secret = models.CharField(max_length=1)
    html = models.CharField(max_length=1)
    notice = models.CharField(max_length=1, blank=True, null=True)
    upfile1 = models.CharField(max_length=50, db_comment='Attachment 1')
    upfile2 = models.CharField(max_length=50, db_comment='Attachment 2')
    ori_upfile1 = models.CharField(max_length=200, db_comment='Attachment 1 Original file name')
    ori_upfile2 = models.CharField(max_length=200, db_comment='Attachment 2 Original file name')
    updir = models.CharField(max_length=50, blank=True, null=True, db_comment='Attachment file path')
    view_member = models.TextField(db_comment='Viewer administrator identification number list')
    reg_date = models.IntegerField(db_comment='Creation date (Timestamp)')
    partner_no = models.CharField(max_length=20)

    class Meta:
        db_table = 'wm_intra_board'
        db_table_comment = 'Intranet bulletin board'


class IntraBoardConfig(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    db = models.CharField(max_length=20, db_comment='Community code')
    title = models.CharField(max_length=50, db_comment='Title')
    total_content = models.IntegerField(db_comment='Number of posts')
    auth_list = models.CharField(max_length=2, db_comment='List view permission')
    auth_write = models.CharField(max_length=2, db_comment='Permission to write')
    auth_view = models.CharField(max_length=2, db_comment='Permission to view posts')
    auth_reply = models.CharField(max_length=2)
    auth_comment = models.CharField(max_length=2, db_comment='Permission to write comments')
    auth_upload = models.CharField(max_length=2, db_comment='File upload permission')
    team = models.TextField()
    upfile_ext = models.CharField(max_length=50, blank=True, null=True)
    upfile_size = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        db_table = 'wm_intra_board_config'
        db_table_comment = 'Intranet bulletin board permission settings'


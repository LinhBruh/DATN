# TODO (Lab 2): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - Bucket tên <name_prefix>-lake-<account_id>, force_destroy theo biến
# - Mã hoá AES256, chặn toàn bộ public access
# - Lifecycle: athena-results/ xoá sau 7 ngày, errors/ sau 30 ngày, bronze/ chuyển STANDARD_IA sau 30 ngày
# - Tham khảo bootstrap/main.tf (gần giống)

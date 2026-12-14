# TODO (Lab 5): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - Role đọc Kinesis + ghi S3
# - Đích extended_s3, GZIP, dynamic partitioning theo event_type (MetadataExtraction + JQ)
# - AppendDelimiterToRecord để mỗi record một dòng
# - Bẫy: buffering_size tối thiểu 64 MB khi bật dynamic partitioning

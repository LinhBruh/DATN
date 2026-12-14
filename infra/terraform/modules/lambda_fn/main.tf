# TODO (Lab 3): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - IAM role cho Lambda + AWSLambdaBasicExecutionRole + policy_json tuỳ chọn
# - archive_file gom nhiều file từ map var.files (dynamic source)
# - Log group có retention, tạo TRƯỚC function
# - aws_lambda_function python3.12, arm64, source_code_hash
# - Lab 4: event source mapping từ Kinesis khi kinesis_source_arn khác null (ReportBatchItemFailures)

# TODO (Lab 4): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - Thing, certificate, policy (chỉ Connect client airq-sim*, Publish airq/sensors/*)
# - Topic rule chuyển airq/sensors/+ sang Kinesis, kèm role
# - Bẫy: partition_key cần $${topic(3)} để Terraform không nội suy

# TODO (Lab 3): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - Role cho scheduler.amazonaws.com, chỉ được invoke đúng Lambda đích
# - aws_scheduler_schedule với for_each trên var.schedules, input là JSON {sources: [...]}

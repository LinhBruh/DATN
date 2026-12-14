# TODO (Lab 5): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - 3 database Glue: <db_prefix>_bronze / _silver / _gold
# - Bảng bronze observations (OpenX JSON SerDe), partition event_type/dt/hr bằng partition projection
# - Cột: xem các trường event trong poller/handler.py và simulator
# - Workgroup Athena có giới hạn bytes_scanned_cutoff

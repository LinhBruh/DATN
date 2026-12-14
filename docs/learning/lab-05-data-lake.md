# Lab 5: Data lake với Firehose, Glue, Athena

**Viết**: module `firehose`, `analytics`.

## Nghĩ trước
1. Athena tính tiền theo dữ liệu quét. Partition và nén giảm chi phí thế nào?
2. Nhiều file nhỏ trên S3 hại gì cho truy vấn?

## Các bước
1. **firehose**: làm bản đơn giản trước (không dynamic partitioning), thấy file trên S3 rồi mới nâng cấp.
   Prefix cuối cùng: `bronze/event_type=.../dt=.../hr=.../`.
2. **analytics**: tự suy ra danh sách cột từ các event trong poller và simulator. Cột partition **không** được lặp lại trong danh sách cột.
3. Thêm partition projection thay cho crawler.

## Kiểm tra
- Chạy `make poll-now`, đợi khoảng 5 phút rồi `aws s3 ls s3://<bucket>/bronze/ --recursive`
- Trên Athena: `SELECT event_type, count(*) FROM airq_bronze.observations WHERE dt = '<hôm nay, UTC>' GROUP BY 1`
- So "Data scanned" khi có và không có điều kiện `dt`. Ghi lại số liệu cho báo cáo.

## Câu hỏi bảo vệ
1. Partition projection khác crawler và `MSCK REPAIR TABLE` thế nào?
2. Partition `dt` theo giờ UTC lúc ghi hay giờ đo? Ảnh hưởng gì tới truy vấn theo ngày Việt Nam?

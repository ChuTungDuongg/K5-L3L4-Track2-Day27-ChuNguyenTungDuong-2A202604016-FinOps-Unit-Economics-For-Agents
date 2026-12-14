# Báo cáo chi phí theo tenant và tính năng

Hai bảng phân bổ cùng một khoản chi phí của các yêu cầu có nhãn `env:prod`.
Mỗi yêu cầu xuất hiện trong cả hai bảng nên không cộng hai dòng tổng.

## Yêu cầu thiếu trường bắt buộc

- `req-007` thiếu `user_id`.
- `req-008` thiếu `feature`.

Các yêu cầu thiếu trường bắt buộc chiếm 5,8% tổng chi phí trong môi trường `prod`.
Nhóm `(untagged)` ở bảng đầu gồm các yêu cầu chưa xác định được tenant.
Ở bảng sau, nhóm này gồm các yêu cầu chưa xác định được tính năng.

## Chi phí theo đơn vị sử dụng (tenant)

| tenant | Cost (USD) | Share |
|---|---:|---:|
| acme | $0.1320 | 40.8% |
| lawfirm | $0.1160 | 35.8% |
| startup_x | $0.0487 | 15.1% |
| (untagged) | $0.0270 | 8.3% |
| **Tổng** | **$0.3237** | **100%** |

## Chi phí theo tính năng

| feature | Cost (USD) | Share |
|---|---:|---:|
| summary | $0.1290 | 39.8% |
| contract_review | $0.1160 | 35.8% |
| support_chat | $0.0570 | 17.6% |
| (untagged) | $0.0180 | 5.6% |
| faq_bot | $0.0037 | 1.2% |
| **Tổng** | **$0.3237** | **100%** |

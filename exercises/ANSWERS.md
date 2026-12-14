# Bài làm Ngày 27 · FinOps

Họ tên: Chu Nguyễn Tùng Dương

Mã sinh viên: 2A202604016

Các phép tính dùng bảng giá trong [common/pricing.py](common/pricing.py) và dữ liệu của đề. Đơn vị tiền tệ là USD.

## Bài 1 · Unit economics

1. [Kết quả chạy](cost_ledger.txt) cho thấy một lượt Haiku chỉ tốn 0,0005 USD, bằng **1/20** lượt Sonnet (0,0100 USD). Nhưng tính trên mỗi ticket agent giải quyết được, B đắt gấp **3,93 lần** A. Riêng 30 lần chuyển cho người xử lý đã chiếm 45/45,40 = **99,12%** chi phí của B.

   | Cấu hình (100 ticket) | Số lượt gọi | Model | Công cụ | Chuyển cho người | Tổng | Agent giải quyết | USD/ticket đã giải quyết |
   |---|---:|---:|---:|---:|---:|---:|---:|
   | A · Sonnet | 300 | 3,00 | 0,20 | 12,00 | 15,20 | 92 | 0,1652 |
   | B · Haiku | 400 | 0,20 | 0,20 | 45,00 | 45,40 | 70 | 0,6486 |

2. Gọi `h` là chi phí mỗi lần chuyển cho người. Giải `(3.20 + 8h) / 92 = (0.40 + 30h) / 70` được **h ≈ 0,08509 USD/lần**. Trên mức này, A rẻ hơn.
3. Nếu đếm request, B có vẻ phục vụ nhiều hơn vì gọi tới 400 lần. Thực tế B giải quyết ít hơn A 22 ticket trên cùng 100 đầu vào. Đơn giá token cũng bỏ qua lượt thử lại, phí công cụ và công xử lý các ca thất bại.

## Bài 2 · Visibility & attribution

1. Trong [báo cáo prod](showback.md), **acme** đứng đầu với 0,1320 USD (40,8%), tiếp theo là lawfirm với 0,1160 USD. Dữ liệu chỉ gồm ngày 01/12/2026. Khoản chưa rõ tenant của `req-012` là 0,0270 USD (8,3%). Nếu khoản này thuộc lawfirm, tổng của họ sẽ là 0,1430 USD và thứ hạng đảo chiều. Cần đối soát trước khi kết luận cho cả tháng.
2. Gateway lấy `user_id` từ phiên xác thực, `feature` từ tuyến xử lý và `model` từ quyết định định tuyến cuối cùng. Tác vụ nền dùng ID tài khoản dịch vụ. Chỉ từ chối trước khi gọi model nếu vẫn thiếu một trong ba trường. Hiện `req-007` và `req-008` thiếu tag bắt buộc, chiếm 0,01875/0,32375 = **5,8%** chi phí prod. Cả hai đều xác định được tenant.
3. Em chọn **showback** để các nhóm kiểm tra số liệu trước khi tính tiền. Rủi ro là các nhóm chưa chịu chi phí trực tiếp có thể bỏ qua cảnh báo. Mỗi tenant nên có người phụ trách rà soát ngân sách hằng tuần.

## Bài 3 · Routing & cascade theo Pareto

1. 
2. 
3. 
4. 

## Bài 4 · Prompt caching

1. 
2. 
3. 
4. (tuỳ chọn)

## Bài 5 · Semantic-cache trap

1. 
2. 
3. 
4. (tuỳ chọn)

## Bài 6 · Log sampling

1. 
2. 
3. 
4. 

## Bài 7 · Cut-validation gate

1. 
2. 
3. 
4. 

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

1. Với [1.000 ticket, seed 42](pareto.csv), ngưỡng **0,6** chuyển 174 ticket lên Sonnet và giải quyết đúng 905 ticket (90,5%). Chi phí mỗi ticket giải quyết được là 0,001994 USD, giảm **75,64%** so với 0,008186 USD khi gọi thẳng Sonnet. Ngưỡng 0,5 chỉ đạt 87,4%.
2. Khi [tính thêm 1,50 USD mỗi lần chuyển cho người](pareto_human.csv), ngưỡng tốt nhất trong 11 mức là **1,0**. Số ca cần người xử lý giảm từ 95 xuống 17 so với ngưỡng 0,6, tiết kiệm 117 USD tiền công. Chi phí mỗi ticket giải quyết được giảm từ 0,15945 xuống 0,03454 USD.
3. Khi chỉ tính phí model, duy nhất ngưỡng **1,0** đắt hơn gọi thẳng Sonnet, cao hơn 5% do cả 1.000 ticket đều gọi hai model mà số ca giải quyết vẫn là 983. Khi thêm tiền công, **cả 11 ngưỡng** đều đắt hơn Sonnet trực tiếp (0,03413 USD/ticket), kể cả ngưỡng 1,0.
4. Trước khi triển khai, em sẽ kiểm tra độ tin cậy của điểm confidence trên ticket thật theo độ khó, tenant và ngôn ngữ. Sau đó chạy thử trên một phần lưu lượng, theo dõi tỷ lệ giải quyết, số ca chuyển cho người, chi phí thực, p95 độ trễ và thời gian tới token đầu tiên (TTFT). Nếu vi phạm SLO thì quay lại cấu hình cũ.

![Chi phí và tỷ lệ giải quyết theo ngưỡng khi chỉ tính phí model](pareto.png)

## Bài 4 · Prompt caching

1. Với Sonnet, tỷ lệ trúng cache hòa vốn là **20,83% cho 5 phút** và **51,28% cho 1 giờ**, tính theo `(write − 1) / (write − read)`. TTL dài đáng tiền nếu nhiều lượt tái sử dụng đến sau 5 phút và phần tiết kiệm bù được phí ghi cao hơn. Ví dụ, khi TTL 5 phút đạt 80%, TTL 1 giờ cần đạt **trên 87,69%** mới rẻ hơn.
2. Đặt mã đơn trước làm đổi khóa cache ngay khi mã thay đổi. Trong 10 lượt mô phỏng, chỉ A1 và B2 lặp lại nên trúng **2/10**, so với **9/10** khi 8.000 token cố định đứng trước. Mỗi lần trượt vẫn phải ghi prefix mới với giá gấp 1,25 lần giá input ở TTL 5 phút.
3. Với tỷ lệ trúng 80%, chi phí giảm từ 0,02140 xuống 0,01004 USD/lượt, tương ứng từ 64.200 xuống 30.120 USD/tháng ở 100.000 lượt/ngày trong 30 ngày. Riêng 500 token đầu ra tốn 0,005 USD (**49,8%**). Em sẽ rút gọn mẫu trả lời và giới hạn độ dài theo tác vụ, rồi đo lại tỷ lệ giải quyết để tránh bỏ sót thông tin.
4. [Đo bằng llama.cpp](ex04_prompt_caching/benchmark_prefix.py) trên CPU với SmolLM2-135M-Instruct Q4_K_M, 6 luồng, 3 vòng × 10 mã đơn mỗi cách sắp xếp. [Kết quả từng lượt](prefix_benchmark.csv) cho thấy khi đặt phần ổn định trước, **27/30** lượt dùng lại ít nhất 1.024 token và TTFT trung vị là **75,31 ms**. Đặt mã đơn trước cho **0/30** lượt và **3.843,22 ms**. KV cache trong phép đo chỉ giữ chuỗi liền trước nên A1, B2 lặp cách quãng không trúng. TTFT tính từ lúc đưa token vào model đã khởi động đến khi nhận token đầu tiên.

## Bài 5 · Semantic-cache trap

1. Ở ngưỡng **0,85**, trigram cho 8 lần trúng cache trong 16 cặp, trong đó 7 lần sai. Tỷ lệ sai trên số lần trúng là **7/8 = 87,5%**. Ví dụ, đơn #48213 và #48291 có điểm 0,892. Dùng lại câu trả lời có thể báo nhầm vị trí đơn và làm lộ thông tin khách khác.
2. Nâng ngưỡng lên **0,95** làm số lần trúng về 0, mất cả câu trả lời đúng. Mức sai 0% lúc này chỉ là quy ước khi không có lượt trúng. Giữ ngưỡng 0,85 và đối chiếu mã vẫn giữ được 1 lượt đúng, loại cả 7 lượt sai.
3. Hai câu “đã hoàn tiền” và “chưa hoàn tiền” có thể cùng mã đơn. Ngày viết bằng chữ hoặc việc đảo vai trò hai mã cũng không làm đổi tập mã. Cần kiểm tra thêm ý định, phủ định, thời gian và quyền truy cập của người hỏi trước khi dùng lại dữ liệu riêng.
4. [Thí nghiệm embedding thật](ex05_semantic_cache_trap/compare_embeddings.py) dùng MiniLM đa ngôn ngữ chạy cục bộ. Ở ngưỡng 0,85, số lần trúng đúng tăng từ 1 lên 4, tỷ lệ sai giảm còn **8/12 = 66,7%**, nhưng cả 8 cặp khác đáp án đều bị nhận nhầm. Ngay ở 0,95 vẫn có 6 lần sai. Khi đối chiếu mã ở 0,85, MiniLM giữ 4 lần đúng và không còn lần sai nào trên [16 cặp đã đo](embedding_comparison.csv).

## Bài 6 · Log sampling

1. [Kết quả chạy](sampling.txt) với 5.000 trace (seed 7) cho thấy số log giảm từ 50.000 xuống **8.538**, tương đương **5,86 lần**. Riêng 567 trace bắt buộc giữ đã chiếm 5.670 log, vượt cả mức 5.000 log nếu muốn giảm 10 lần. Chính sách giữ đủ **98/98 ERROR**. Với 1 triệu log mỗi ngày, mỗi log 4 KB, chi phí ước tính giảm từ 2,10 xuống 0,36 USD/ngày.
2. Một giá trị `bucket(trace_id)` giữ các bước cùng cấp độ của một trace đi cùng nhau. Dưới 1% thì giữ cả INFO và DEBUG, từ 1% đến dưới 10% chỉ giữ INFO. Lấy mẫu độc lập từng dòng có thể giữ kết quả gọi công cụ nhưng mất bước dẫn đến kết quả đó.
3. Lúc bắt đầu request chưa biết tổng thời gian hay chi phí cuối cùng. Head sampling có thể bỏ một trace ban đầu bình thường nhưng sau đó thử lại nhiều lần, vượt 10 giây hoặc 1 USD. Tail sampling chờ đủ dữ liệu để giữ cả diễn biến trước khi vượt ngưỡng.
4. Em sẽ tăng DEBUG từ 1% lên 5% cho riêng tính năng cần kiểm tra trong 30 phút và đặt hạn mức theo số sự kiện. Khi gần chạm ngân sách, giảm lấy mẫu INFO của nhóm bình thường khác trước, giữ nguyên các trace bắt buộc và tự động khôi phục tỷ lệ cũ khi hết giờ.

## Bài 7 · Cut-validation gate

[Kết quả chạy bốn ứng viên](gate_results.txt) dùng baseline riêng của bài 7 (eval 0,920 và 0,00819 USD/ticket). Gate yêu cầu eval từ 0,900, giảm tối đa 0,020, p95 độ trễ tối đa 4.000 ms, p95 TTFT tối đa 800 ms và chi phí phải giảm.

| Ứng viên | USD/ticket đã giải quyết | Eval | p95 độ trễ (ms) | p95 TTFT (ms) | Kết quả | Mã thoát |
|---|---:|---:|---:|---:|---|---:|
| Cascade 0,6 | 0,00199 | 0,905 | 3.900 | 700 | **PASS** | 0 |
| Chỉ Haiku | 0,00049 | 0,818 | 1.900 | 300 | FAIL · `eval_below_min`, `eval_regression` | 1 |
| Mã đơn trước | 0,00910 | 0,920 | 3.350 | 560 | FAIL · `no_savings` | 1 |
| Scale-to-zero | 0,00680 | 0,920 | 9.400 | 8.900 | FAIL · `latency_p95`, `ttft_p95` | 1 |

1. **Chỉ Haiku** rẻ nhất, giảm khoảng 94% chi phí. Điểm 0,818 thấp hơn mức tối thiểu và giảm 0,102 so với baseline, vượt xa mức giảm cho phép. Chỉ cascade 0,6 qua cả năm điều kiện.
2. Em sẽ tắt máy ban đêm và tạm chuyển request đầu sang API đang sẵn sàng trong lúc máy khởi động. Khi model đã sẵn sàng mới chuyển lưu lượng trở lại. Cần đo lại cả hai p95 và cộng phí API vào chi phí sau thay đổi để kiểm tra phần tiết kiệm còn lại.
3. Mục tiêu của lần thay đổi này là giảm chi phí trên mỗi ticket giải quyết được. Đặt mã đơn trước làm chi phí tăng **11,11%** dù chất lượng và độ trễ giữ nguyên. Nếu chỉ xét SLO thì cấu hình đắt hơn vẫn được triển khai.
4. Em sẽ chạy `gate.py` trong CI cho từng thay đổi router hoặc cache và kiểm tra lại trên lưu lượng thử trước khi triển khai rộng. Mã thoát 1 chặn triển khai. Chỉ trưởng nhóm phụ trách dịch vụ cùng chủ sở hữu SLO được duyệt ngoại lệ có thời hạn, kèm lý do, người theo dõi và điều kiện quay lui.

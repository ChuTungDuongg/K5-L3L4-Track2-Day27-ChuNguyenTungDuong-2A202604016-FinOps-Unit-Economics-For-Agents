# Bài làm Ngày 27 · FinOps

Họ tên: Chu Nguyễn Tùng Dương

Mã sinh viên: 2A202604016

Bài làm dùng [đơn giá trong đề](common/pricing.py) và số token đầu vào, đầu ra để ước tính chi phí của Sonnet và Haiku. Tỷ lệ giải quyết ticket lấy từ các kịch bản giả lập. Các phép tính này không gọi API Claude.

Hai thí nghiệm bổ sung ở bài 4 và bài 5 chạy trực tiếp trên máy với SmolLM2 và MiniLM. Các mức chi phí trong báo cáo tính bằng USD.

## Bài 1 · Unit economics

1. Trong [kịch bản 100 ticket](cost_ledger.txt), mỗi lượt gọi có 3.000 token đầu vào và 400 token đầu ra. Chi phí mỗi lượt là 0,0100 USD với Sonnet (A) và 0,0005 USD với Haiku (B), nên B chỉ tốn 1/20 chi phí của A. Tính trên mỗi ticket mà hệ thống tự giải quyết, B lại đắt gấp **3,93 lần** A vì riêng 30 ticket chuyển cho nhân viên đã tốn 45 USD, chiếm 99,12% tổng chi phí 45,40 USD của B.

   | Cấu hình (100 ticket) | Số lượt gọi | Model | Công cụ | Chuyển cho người | Tổng | Agent giải quyết | USD/ticket đã giải quyết |
   |---|---:|---:|---:|---:|---:|---:|---:|
   | A · Sonnet | 300 | 3,00 | 0,20 | 12,00 | 15,20 | 92 | 0,1652 |
   | B · Haiku | 400 | 0,20 | 0,20 | 45,00 | 45,40 | 70 | 0,6486 |

2. Gọi `h` là chi phí chuyển một ticket cho nhân viên. Hai cấu hình có cùng chi phí trên mỗi ticket tự giải quyết khi `(3.20 + 8h) / 92 = (0.40 + 30h) / 70`. Giải phương trình cho kết quả **h ≈ 0,08509 USD/lần**. Nếu chi phí chuyển cao hơn mức này thì A rẻ hơn B.
3. Trên cùng tập 100 ticket, B gọi mô hình 400 lần nhưng giải quyết ít hơn A 22 ticket. Nếu chỉ đếm lượt gọi, mỗi lần thử lại cũng được tính thêm một lượt phục vụ. Đơn giá token cũng bỏ qua số lượt gọi bổ sung, phí công cụ và tiền công xử lý các ticket còn lại.

## Bài 2 · Visibility & attribution

1. Theo [báo cáo chi phí](showback.md), acme đứng đầu với 0,1320 USD (40,8%), tiếp theo là lawfirm với 0,1160 USD. Khoản 0,0270 USD (8,3%) của `req-012` nằm trong nhóm `(untagged)` vì chưa xác định được đơn vị sử dụng (tenant). Nếu phân bổ khoản này cho lawfirm, tổng chi phí của lawfirm sẽ đạt 0,1430 USD và vượt acme. Dữ liệu chỉ có ngày 01/12/2026 nên chưa đủ để kết luận cho cả tháng.
2. Trước khi gọi mô hình, cổng API cần lấy `user_id` từ phiên xác thực, `feature` từ tuyến xử lý và `model` từ bộ định tuyến. Với tác vụ nền, cổng sử dụng mã tài khoản dịch vụ. Chỉ từ chối yêu cầu nếu sau bước này vẫn thiếu trường bắt buộc. Trong dữ liệu mẫu, `req-007` thiếu `user_id` và `req-008` thiếu `feature`. Cả hai đều có tenant và chiếm tổng cộng 0,01875/0,32375 ≈ 5,8% chi phí của môi trường `prod`.
3. Nên bắt đầu bằng báo cáo phân bổ chi phí (showback) để từng đơn vị đối soát trước khi thu tiền. Khi chưa phải trực tiếp thanh toán, các đơn vị dễ bỏ qua cảnh báo vượt chi. Mỗi đơn vị nên cử một người rà soát ngân sách hằng tuần.

## Bài 3 · Routing & cascade theo Pareto

1. Trên [1.000 ticket giả lập với seed 42](pareto.csv), **0,6** là ngưỡng có chi phí thấp nhất mà vẫn đạt tỷ lệ giải quyết tối thiểu 90%. Hệ thống chuyển 174 ticket lên Sonnet và giải quyết được 905 ticket (90,5%), trong khi ngưỡng 0,5 chỉ đạt 87,4%. Chi phí trên mỗi ticket giải quyết được giảm từ 0,008186 USD khi dùng riêng Sonnet xuống 0,001994 USD, tương đương **75,64%**.
2. Khi [tính thêm 1,50 USD cho mỗi ticket chuyển cho nhân viên](pareto_human.csv), ngưỡng tối ưu trong 11 mức khảo sát tăng từ 0,6 lên **1,0**. Số ticket cần nhân viên xử lý giảm từ 95 xuống 17, tiết kiệm 117 USD tiền công. Khoản này bù được phần chi phí gọi Sonnet tăng thêm, nên chi phí trên mỗi ticket giải quyết được giảm từ 0,15945 xuống 0,03454 USD.
3. Nếu chỉ tính phí mô hình, ngưỡng 1,0 là trường hợp duy nhất đắt hơn dùng riêng Sonnet. Cả 1.000 ticket đều qua Haiku trước khi chuyển đến Sonnet nên chi phí tăng 5%, trong khi số ticket giải quyết được vẫn là 983. Nếu tính thêm tiền công, dùng riêng Sonnet chỉ tốn 0,03413 USD/ticket, thấp hơn cả 11 phương án kết hợp.
4. Trước khi áp dụng, cần đối chiếu điểm tin cậy của Haiku với tỷ lệ trả lời đúng trên ticket thực tế, chia theo độ khó, tenant và ngôn ngữ. Khi thử nghiệm trên một phần lưu lượng, cần theo dõi tỷ lệ giải quyết, số ticket chuyển cho nhân viên và chi phí thực tế. Nếu phân vị thứ 95 (p95) của độ trễ hoặc thời gian chờ token đầu tiên (TTFT) vượt mục tiêu dịch vụ (SLO), hệ thống cần quay lại cấu hình cũ.

![Chi phí và tỷ lệ giải quyết theo ngưỡng khi chỉ tính phí mô hình](pareto.png)

## Bài 4 · Prompt caching

1. Với Sonnet, tỷ lệ trúng bộ nhớ đệm (cache) để hòa vốn là **20,83%** khi thời gian lưu (TTL) là 5 phút và **51,28%** khi TTL là 1 giờ. Hai tỷ lệ này tính theo công thức `(write − 1) / (write − read)`. Chỉ nên kéo dài TTL khi số lượt dùng lại trong khoảng sau 5 phút đến 1 giờ đủ bù phí ghi tăng thêm. Chẳng hạn, nếu TTL 5 phút đã đạt 80% thì TTL 1 giờ phải đạt trên 87,69% mới tiết kiệm hơn.
2. Khi mã đơn nằm ở đầu câu lệnh, mỗi mã mới tạo ra một khóa cache khác dù 8.000 token cố định phía sau vẫn giống nhau. Trong 10 lượt mô phỏng, chỉ A1 và B2 lặp lại nên tỷ lệ trúng là 2/10. Đưa phần cố định lên đầu giúp tăng tỷ lệ này lên 9/10. Mỗi lượt trượt cache vẫn phải ghi lại phần đầu với đơn giá gấp 1,25 lần giá token đầu vào ở TTL 5 phút.
3. Với tỷ lệ trúng 80%, chi phí mỗi lượt giảm từ 0,02140 xuống 0,01004 USD. Với 100 000 lượt mỗi ngày trong 30 ngày, tổng chi phí giảm từ 64 200 xuống 30 120 USD. Sau khi dùng cache, 500 token đầu ra tốn 0,005 USD, chiếm 49,8% chi phí một lượt. Có thể rút gọn mẫu trả lời và giới hạn độ dài theo tác vụ, sau đó đo lại tỷ lệ giải quyết để kiểm tra ảnh hưởng đến chất lượng.
4. [Thí nghiệm với llama.cpp](ex04_prompt_caching/benchmark_prefix.py) chạy SmolLM2-135M-Instruct Q4_K_M trên CPU với 6 luồng. Cả hai cách sắp xếp đều dùng cùng một chuỗi 10 lượt hỏi, lặp lại 3 vòng. Theo [số liệu từng lượt](prefix_benchmark.csv), khi phần cố định đứng trước, 27/30 lượt (90%) dùng lại ít nhất 1.024 token và TTFT trung vị là 75,31 ms. Khi mã đơn đứng trước, tỷ lệ này là 0/30 (0%) và TTFT trung vị là 3.843,22 ms. Bộ nhớ đệm KV chỉ giữ chuỗi liền trước nên các mã A1 và B2 lặp cách quãng không trúng cache. TTFT được đo từ lúc đưa token vào mô hình đã khởi động đến khi nhận token đầu tiên.

## Bài 5 · Semantic-cache trap

1. Ở ngưỡng 0,85, phương pháp so khớp theo cụm ba ký tự (trigram) cho 8 lượt trúng cache trên 16 cặp câu hỏi. Trong 8 lượt đó, 7 lượt dùng sai câu trả lời, tương ứng **87,5%**. Chẳng hạn, hai câu hỏi về đơn #48213 và #48291 có độ tương đồng 0,892. Việc dùng lại câu trả lời của đơn trước có thể báo sai vị trí giao hàng và tiết lộ thông tin của khách khác.
2. Khi nâng ngưỡng lên 0,95, cả 16 cặp đều trượt cache, kể cả cặp từng cho câu trả lời đúng. Chương trình quy ước tỷ lệ sai bằng 0% khi không có lượt trúng. Ở ngưỡng 0,85, việc đối chiếu mã vẫn giữ được 1 lượt đúng và loại cả 7 lượt sai.
3. Hai câu “đã hoàn tiền” và “chưa hoàn tiền” có thể chứa cùng mã đơn nhưng khác trạng thái giao dịch. Bộ lọc cũng bỏ sót ngày viết bằng chữ và trường hợp hai mã đổi vai trò cho nhau. Trước khi dùng lại câu trả lời, cần kiểm tra ý định của người hỏi, từ phủ định, mốc thời gian và quyền truy cập dữ liệu.
4. [Thí nghiệm với MiniLM đa ngôn ngữ](ex05_semantic_cache_trap/compare_embeddings.py) cho thấy ở ngưỡng 0,85, số lượt đúng tăng từ 1 lên 4 so với trigram. Tỷ lệ sai giảm còn 8/12 ≈ 66,7%, nhưng số lượt sai lại tăng từ 7 lên 8 vì mô hình nhận nhầm cả 8 cặp khác đáp án. Ngay ở ngưỡng 0,95 vẫn có 6 lượt sai. Khi kết hợp MiniLM với bộ lọc mã ở ngưỡng 0,85, hệ thống giữ được 4 lượt đúng và loại toàn bộ lượt sai trên [16 cặp đã đo](embedding_comparison.csv).

## Bài 6 · Log sampling

1. Với 5.000 lượt xử lý (trace) giả lập và seed 7, [số bản ghi](sampling.txt) giảm từ 50.000 xuống 8.538, tức giảm **5,86 lần**. Muốn giảm 10 lần, hệ thống chỉ được giữ tối đa 5.000 bản ghi, trong khi riêng 567 trace bắt buộc giữ đã có 5.670 bản ghi. Chính sách giữ đủ 98/98 bản ghi ERROR. Với 1 triệu bản ghi mỗi ngày và dung lượng 4 KB mỗi bản ghi, chi phí ước tính giảm từ 2,10 xuống 0,36 USD/ngày.
2. Hệ thống dùng chung `bucket(trace_id)` để các bản ghi cùng cấp độ trong một trace được giữ hoặc loại cùng nhau. Với trace thông thường, hệ thống giữ cả INFO và DEBUG nếu giá trị này dưới 1%, chỉ giữ INFO nếu giá trị từ 1% đến dưới 10% và bỏ cả hai nếu giá trị từ 10% trở lên. Nếu lấy mẫu từng dòng độc lập, có thể còn kết quả gọi công cụ nhưng mất các bước dẫn tới kết quả đó.
3. Nếu quyết định giữ hay bỏ ngay khi nhận yêu cầu (head sampling), hệ thống chưa biết tổng thời gian và chi phí xử lý. Một yêu cầu tưởng như bình thường có thể phải thử lại nhiều lần, vượt 10 giây hoặc 1 USD. Việc lấy mẫu khi trace kết thúc (tail sampling) giúp giữ cả những bước xảy ra trước khi vượt ngưỡng.
4. Có thể tăng tỷ lệ giữ DEBUG từ 1% lên 5% trong 30 phút cho riêng tính năng cần kiểm tra. Để giới hạn chi phí, cần đặt hạn mức số bản ghi và giảm tỷ lệ lấy mẫu INFO của các nhóm thông thường khác khi gần hết ngân sách. Các trace bắt buộc vẫn được giữ nguyên và tỷ lệ lấy mẫu tự động trở về mức cũ sau 30 phút.

## Bài 7 · Cut-validation gate

[Kết quả kiểm tra bốn phương án](gate_results.txt) dùng mốc đối chiếu riêng của bài 7. Phương án chỉ dùng Sonnet có điểm đánh giá 0,920 và chi phí 0,00819 USD trên mỗi ticket giải quyết được. Điểm 0,920 này khác với tỷ lệ giải quyết 98,3% trên tập giả lập ở bài 3.

Để đạt yêu cầu, phương án mới phải giảm chi phí, đạt ít nhất 0,900 điểm và không giảm quá 0,020 điểm so với mốc đối chiếu. Giới hạn p95 là 4.000 ms cho độ trễ và 800 ms cho TTFT.

| Ứng viên | USD/ticket đã giải quyết | Eval | p95 độ trễ (ms) | p95 TTFT (ms) | Kết quả | Mã thoát |
|---|---:|---:|---:|---:|---|---:|
| Cascade 0,6 | 0,00199 | 0,905 | 3.900 | 700 | **PASS** | 0 |
| Chỉ Haiku | 0,00049 | 0,818 | 1.900 | 300 | FAIL · `eval_below_min`, `eval_regression` | 1 |
| Mã đơn trước | 0,00910 | 0,920 | 3.350 | 560 | FAIL · `no_savings` | 1 |
| Scale-to-zero | 0,00680 | 0,920 | 9.400 | 8.900 | FAIL · `latency_p95`, `ttft_p95` | 1 |

1. Phương án chỉ dùng Haiku có chi phí thấp nhất, giảm khoảng 94% so với mốc đối chiếu. Tuy nhiên, điểm 0,818 thấp hơn mức tối thiểu và mức giảm 0,102 vượt giới hạn cho phép. Chỉ phương án kết hợp Haiku với Sonnet ở ngưỡng 0,6 đáp ứng cả năm điều kiện.
2. Vẫn có thể tắt máy chủ ban đêm nếu chuyển các yêu cầu đầu tiên sang một API sẵn sàng phục vụ trong lúc máy chủ khởi động. Khi mô hình đã sẵn sàng, hệ thống chuyển lưu lượng trở lại. Cần đo lại p95 của cả độ trễ và TTFT, đồng thời tính thêm phí API để xác định mức tiết kiệm thực tế.
3. Mục tiêu là giảm chi phí trên mỗi ticket giải quyết được. Đặt mã đơn ở đầu làm chi phí tăng **11,11%** dù điểm đánh giá và độ trễ giữ nguyên. Nếu bỏ điều kiện chi phí phải giảm, cả phương án đắt hơn lẫn phương án không tiết kiệm được gì đều có thể qua vòng kiểm tra.
4. Nên chạy `gate.py` trong quy trình tích hợp liên tục (CI) mỗi khi thay đổi bộ định tuyến hoặc cấu hình cache và kiểm tra lại trên lưu lượng thử trước khi triển khai rộng. Mã thoát 1 sẽ chặn triển khai. Mọi ngoại lệ cần có thời hạn và phải được cả trưởng nhóm dịch vụ lẫn người phụ trách SLO phê duyệt. Mỗi ngoại lệ cần ghi rõ lý do, người theo dõi và điều kiện quay lại cấu hình cũ.

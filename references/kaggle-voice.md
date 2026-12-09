# OmniVoice trên Kaggle — luồng Video-Studio

Đối chiếu code/luật ngày **09/11/2026**. Dùng trong phạm vi Đại ca đã cho phép, không tự cấp quyền tạo giọng/đổi mẫu/upload nơi mới. Đọc thêm `docs/voicestudio-omnivoice.md` và `AGENTS.md` §2 của Video-Studio.

## Tìm đúng công cụ

Đường dẫn tính từ gốc repo, máy này `D:/Dev/Video-Studio`:

| Công cụ | Khả năng và giới hạn đã kiểm từ mã |
|---|---|
| `films/Bi mat do quen/Code/tools/voicestudio/voice_lines.py` | gen/export/join, lexicon, chặn chữ số, pace từng dòng. Export đơn lẻ vẫn mặc định package/metadata chung: truyền `--pkg` riêng, sửa metadata đúng tập trước upload |
| Cùng thư mục: `kaggle_guard.py` | Khóa OS `work/kaggle-voice.lock`, kiểm notebook toàn tài khoản đủ trang trước export và trước push, log `out/kaggle-preflight.json` |
| Cùng thư mục: `kaggle_run.py` | Có guard/tên riêng theo đối số; **vẫn nhận nhiều tập**, thiếu receipt/hash đầy đủ, tự join sau tải. Chỉ truyền một tập; chưa đủ để dùng nguyên xi khi cần xác minh nguồn trước join |
| `work/dq05-voice/run.py` | **Riêng dq05**, UUID/receipt/hash đầu vào và từng file output, resume/download-only, CPU/redo. Có trên máy này; `work/` không được bảo đảm có trên máy mới |
| `work/dq05-voice/review.py`, `asr_local.py`, `import_local_asr.py` | Chọn take/ASR local đối chiếu nguồn; đọc code trước dùng, không áp lệnh dq05 cho tập khác |
| `films/Co the ban/Code/tools/voicestudio/` | Bản lịch sử, không mặc định có guard/lexicon/provenance mới |

Runner thiếu bước bắt buộc dưới đây thì bổ sung trong công cụ riêng của tập trước chạy. Không báo đã tự động hóa nếu code chưa có. Không sửa runner/tập của agent khác để dùng ké.

## Đầu vào và môi trường

- Python `.venv/Scripts/python.exe`, CLI `.venv/Scripts/kaggle.exe`, theo checkout hiện tại; không chép `D:/Quyetnm/...` từ máy khác.
- Phụ thuộc đã dùng: kaggle, six, numpy, soundfile, faster-whisper. Lỗi ghi nhận 09/11: faster-whisper 1.2 gọi `metadata_errors` không còn trong av 19; môi trường đó dùng wheel `av>=11,<15`. Kiểm bản đang cài, không tự nâng toàn bộ giữa lượt.
- Runner đọc `KAGGLE_USERNAME`, `KAGGLE_KEY` từ `.env`; token `KGAT_` chuyển sang `KAGGLE_API_TOKEN` trong môi trường tiến trình. Không in token/đưa vào notebook, chat, log.
- Khóa narration, tagged narration, script/spec, lexicon, FACTS. Lời xuất không còn chữ số/tag. Mẫu và ref_text khớp từng chữ. Ghi SHA-256 đầu vào thật, tham số ref/steps/seed/pace và mã tập.
- Kiểm GPU/quota/Internet trên tài khoản lúc dùng, không hứa “30 giờ miễn phí mỗi tuần”. Dataset và notebook private.

## Trước mỗi lượt, kể cả redo

1. Xác nhận đúng tập và phạm vi đã cho phép. Không hỏi lại phê duyệt đã có, không suy sang giọng/người/đích upload khác.
2. Lấy **khóa OS chung** trước export/package/upload, giữ qua kiểm lần hai, push, chờ, tải/xác minh/nhập kết quả. JSON/PID cũ không chứng minh đang khóa; không xóa lock để vượt hàng đợi. Nhiều checkout dùng cùng tài khoản trên máy phải phối hợp cùng khóa thực: mặc định guard khóa theo repo, không bảo vệ checkout khác.
3. `kernels list --mine` đủ mọi trang, kiểm trạng thái cả notebook private. Với `cached_guard.py` của Giải phẫu máy móc, chỉ hỏi lại ref mới, đổi `lastRunTime` hoặc còn hoạt động. RUNNING/QUEUED/STARTING/PENDING/INITIALIZING/CANCEL_REQUESTED đều chưa rảnh. Query lỗi/trạng thái lạ/phân trang thiếu thì dừng, không coi idle.
4. CLI chỉ thấy phiên mới nhất từng notebook. Khi có trình duyệt đăng nhập, xem **View Active Events** cho phiên cũ/interactive. Ghi thời điểm, số sự kiện đang hoạt động và ref thấy được vào báo cáo riêng tập. Không truy cập được thì ghi chưa kiểm/số chưa biết, không ghi 0. Không Run All/mở phiên tương tác chỉ để xem hàng đợi.
5. Có job chạy/chờ thì đợi có giới hạn; không push thay thế, không tự hủy job người/agent khác. Hết thời gian theo dõi không có nghĩa remote dừng. Khóa máy này không điều phối máy khác.
6. **Kiểm lại ngay trước push**, vẫn giữ khóa; đối chiếu Active Events lại khi có truy cập. Không push tay bỏ guard.

Guard cũ mặc định chờ tối đa 45 phút. Khi chạy, đặt nhịp canh 30 giây, dùng một hàng đợi tuần tự. Nếu gặp 429, nghỉ vài phút trước khi thử lại và tránh quét lại toàn bộ notebook. Nếu batch của chính mình QUEUED quá 5 phút, xác minh đúng notebook và phiên trước khi huỷ bằng trình duyệt, chờ lượt cũ kết thúc rồi gửi lại một lần. Nếu lần hai vẫn kẹt quá 5 phút, kết thúc đúng lượt đó, xác nhận đã dừng rồi chuyển sang luồng tương tác bên dưới. `--wait` của runner chung là thời gian **sau push**, không đổi timeout preflight. Theo dõi job mà vẫn báo tiến độ, không khóa hội thoại bằng một lệnh chờ dài.

## Cách ly từng tập và phiên

- Dataset `<user>/latcat-<ep>-voice-job`, notebook `<user>/latcat-<ep>-voice`; không tái dùng đích chung `latcat-voice-job`/`latcat-omnivoice-voice` cho tập mới.
- Package/notebook/output riêng: `kaggle-job-<ep>`, `kaggle-run-<ep>`, `kaggle-out-<ep>/<run_id>` hoặc tương đương. Mỗi tập độc lập dùng tài nguyên riêng. Ngoại lệ cho ba Short cùng một Long và cùng giọng được mô tả dưới đây.
- Mỗi lượt run_id mới; lưu mã tập, tag, dataset/notebook/version khi có, hash job JSON chính xác, narration/ref và đầu vào khác. Dataset READY trước push; timeout/query lỗi thì dừng.
- Notebook xác nhận mã tập/lượt, ref hash; tạo `run-receipt.json` kèm hash job và từng WAV/JSON. Không nhận takes.zip chỉ vì tên giống/mới tải.

## Ba Short vệ tinh của cùng một Long

- Đánh dấu câu lấy nguyên văn bằng `[LONG:lXX]` và lưu `reuse_from` gồm episode và line. Chọn câu hiểu được khi đứng riêng. Đối chiếu nguyên văn và SHA-256 bản thu Long trước khi ghép, tra nguồn theo thứ tự `audio/el`, `take-override.json`, `audio/takes/`.
- Gom các câu `[RIÊNG]` của ba Short vào đúng một lượt `<ep>-shorts`. Giữ job, hash và biên lai riêng cho từng Short trong cùng dataset/notebook. Kiểm rồi tách take theo job vào `Code/<ep>-sK/audio/takes/` trước khi join.

## Phiên tương tác và tải tự động theo version

Ưu tiên cho lượt voice đã được Đại ca cho phép (29/11/2026). Agent tự thao tác trong trình duyệt đã đăng nhập. CLI ghi file thẳng vào thư mục của lượt, tránh hộp thoại Save As của Windows.

1. Giữ khóa chung, kiểm Active Events, đóng gói đúng tập/run_id và chờ dataset private sẵn sàng. Sau lần kiểm trước push, dùng `kaggle kernels push -p <notebook-dir> --no-run`. Runner đang gọi push thường sẽ tạo batch. Khi chuyển từ một batch kẹt, xác nhận lượt cũ đã kết thúc.
2. Mở đúng bản đầu vào trong editor, kiểm GPU và dataset, bấm **Run All** nếu các ô chưa chạy. Đợi đúng lượt ghi xong `takes.zip` và `run-receipt.json` trong `/kaggle/working/`.
3. Chọn **Save Version → Quick Save → Advanced Settings**, bật lưu **output files**. Ghi **số phiên bản đầu ra** vừa lưu cùng run_id vào plan. `Save & Run All` sẽ chạy lại notebook. [Hướng dẫn Quick Save](https://www.kaggle.com/product-feedback/161328)
4. Kiểm bằng `kaggle kernels files <owner>/<slug>/<version>`. Khi thấy đủ hai file, tải với `kaggle kernels output <owner>/<slug>/<version> -p <thư-mục-riêng-của-run_id> --file-pattern '^(takes\.zip|run-receipt\.json)$'`. Dùng số Quick Save đầu ra. Nếu thiếu file, giữ phiên tương tác, kiểm tùy chọn lưu output và thử lại có giới hạn. [Kaggle CLI](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md)
5. Đối chiếu receipt với plan và kiểm đủ tên/hash từng file theo mục nhận đầu ra rồi mới nhập take và nhả khóa. Nếu runner tải theo slug trần, tải trước theo version vào đúng thư mục của run, sau đó dùng bước xác minh của runner theo hướng dẫn dự án.

Đã kiểm cú pháp CLI 2.2.5 tại máy. Ở thời điểm cập nhật, lần chạy interactive gp06 và khả năng tải theo version có bằng chứng riêng; chuỗi Quick Save có output → CLI ghim version còn chờ lần thử trọn vòng trên tài khoản dự án. Xem mục Kaggle tự động trong `docs/voicestudio-omnivoice.md` của Video-Studio để biết lệnh PowerShell và cách khôi phục.

## Chia câu khi Kaggle cấp hai GPU

Trong Video-Studio, sáu runner `films/*/Code/tools/voice_run.py` áp `enable_gpu_workers(nb)` sau các tùy chỉnh giọng, ASR, seed và retry của từng series. Với notebook độc lập của Bí mật đồ quen, sinh bằng `make_notebook.py <file.ipynb> --gpu-workers`. Phiên đã mở dùng mã đã đóng gói tại thời điểm tạo.

- Một job nhiều câu cũng chia được. Cân theo thời lượng lời dự kiến, mỗi tiến trình chạy một phần trên GPU riêng, từ tổng hợp đến ASR và đọc lại. Gán `CUDA_VISIBLE_DEVICES` trước khi tiến trình con import PyTorch. Cả hai worker có thể cùng ghi `cuda:0` vì mỗi worker chỉ nhìn thấy một GPU. Một GPU hoặc một câu thì dùng một worker.
- Giữ ID câu, giọng mẫu, seed, cấu hình và thứ tự khi nhập. Chia lại batch có thể làm waveform khác dù giữ seed. Kiểm đủ WAV và dòng ASR cho từng phần trước khi đóng gói kết quả toàn lượt.
- Trong log, kiểm GPU thực được gán và số câu từng worker, thời gian TTS, ASR/đọc lại, tổng thời gian đến biên lai. Thanh GPU lúc đang tải model không đo được tốc độ tạo voice. So cùng nội dung và cấu hình với bản một GPU trước khi công bố mức tăng tốc.
- Đã kiểm cục bộ bằng tiến trình đồng thời dùng thiết bị mô phỏng; chưa đo tốc độ hoặc VRAM thật trên hai T4. Chi tiết triển khai ở `docs/voicestudio-omnivoice.md` và `films/Bi mat do quen/Code/tools/voicestudio/gpu_shards.py` của Video-Studio.

## Tạo tiếng và soát

- Luồng hiện tại dùng mẫu 9 giây, 32 bước, batch 8 câu độc lập. Duration theo lời/pace; không kéo tốc độ WAV đã có.
- Chỉnh `make_notebook.py` hoặc generator riêng, sinh lại notebook; không sửa `.ipynb` rồi để nguồn cũ ghi đè.
- Dùng PyTorch sẵn có. Bộ mới thử Whisper `transformers` GPU, fallback faster-whisper CPU theo môi trường; chỉ dẫn cũ “Whisper luôn CPU” đã lỗi thời.
- ASR không gợi ý kịch bản; giữ “không”/phủ định, kiểm số riêng. 97% của runner cũ chỉ tìm câu nghi vấn, không miễn lỗi mất/thừa từ.
- Redo đúng câu, seed khác, giới hạn lượt. Không lặp vô hạn/nới bộ so để nhận bản sai. Chưa phân xử được thì giữ unresolved và cần nghe kiểm.
- CPU cùng model/mẫu trong phạm vi được phép: dq05 có `--cpu --skip-cloud-asr`, ASR local rồi nhập báo cáo đúng hash. Cờ này không thuộc runner chung. CPU chậm hơn, không mở job mới khi lượt trước còn chạy.

## Nhận đầu ra và khôi phục

1. Chờ trạng thái kết thúc. COMPLETE có thể trước output; retry tải có giới hạn vào thư mục **đúng run_id**.
2. Trước nhập take/join, receipt phải khớp mã lượt/tập/tag/job hash/narration/ref với plan; lời/lexicon không đổi khi chạy; danh sách và hash từng WAV/JSON đúng. Từ chối ZIP lẫn tập/tag/thiếu file.
3. Giữ plan, receipt, preflight, proof; không lấy file mới nhất thay bằng chứng phiên.
4. Mất mạng/timeout: tiếp tục theo dõi/tải lượt cũ, **không tự push lại**. dq05 có `--resume-only`, `--download-only` đọc plan lưu; phải kiểm đúng plan. Nhánh này không tự lấy lại khóa đầy đủ nên phối hợp khóa trước nhập vào thư mục take đang dùng.
5. Chọn đúng lời hiện tại, join, sentence spans, ghép liên tục, alignment provenance; dựng lại cue/caption/review. `estimated:false` không biến mốc từ nội suy thành forced alignment.

Runner dq05 hiện chuẩn bị package trước khối guard và có thể join khi ASR còn lệch: phải khắc phục/điều phối trước dùng làm khuôn mới. Receipt chứng minh nguồn, không chứng minh chất lượng. File có sẵn hoặc RUNNING/COMPLETE không đủ để báo “giọng đã đạt”.

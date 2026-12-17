# Task 3 — Environment test report

**Kết quả cuối ngày 02/12/2026 — PASS WITH LIMITATIONS.** Native Gymnasium đã được kiểm tra trên 10 level. Các mục đầu ghi lại lần kiểm thử offline trước đó và các giới hạn của reward baseline.

## 1. Phạm vi và backend
Python 3.13.5. Không cài được Gymnasium/Pygame qua pip; tải trực tiếp cũng không thành công. Log `results/environment_validation/dependency_install_log.txt`. Offline harness dùng Rect shim và Gym API stub để kiểm tra logic; không thay thế native checker, không đưa shim vào runtime chính thức. Test GUI parity chưa thực hiện.

## 2. Kết quả kiểm thử thực tế
| Hạng mục | Kết quả |
|---|---|
| Unit test + regression + reward engine Task 1 | 66 passed, 1 deselected (native checker) |
| Replay scripted success | 10/10; 8 train, 2 test; không teleport |
| Random-action smoke | 30/30 episode kết thúc bình thường; tất cả timeout (40 ticks) |
| Death episode tự nhiên | PASS (level 1) |
| Death unit test | PASS trên 7 level có hazard, đúng luật nguyên tố/acid |
| Timeout | PASS |
| Reset sau episode và chạy lại | PASS trên cả 10 level |
| Gymnasium check_env / Pygame.Rect thật | NOT RUN |
| File map và reward engine/config khớp ZIP gốc | 12/12 byte-identical |

## 3. Kết quả từng level
Team return = tổng scalar reward, không nhân đôi theo số agent. Các quỹ đạo cố định từ Task 2, không phải policy học được.
| Level | Split | Steps | Grade | Subgoal | Interaction | Cooperation | Team return |
|---|---|---:|---|---:|---:|---:|---:|
| 01 | Train | 410 | Perfect | 2 | 0 | 0 | 45.0000 |
| 02 | Train | 320 | Good | 0 | 0 | 0 | 36.8000 |
| 03 | Train | 197 | Perfect | 0 | 1 | 0 | 44.0000 |
| 04 | Train | 406 | Perfect | 2 | 0.5 | 0 | 45.5000 |
| 05 | Train | 441 | Perfect | 0 | 0 | 2 | 45.0000 |
| 06 | Train | 2449 | Perfect | 2 | 0.5 | 2 | 47.5000 |
| 07 | Train | 1400 | Good | 1 | 0 | 4 | 42.3333 |
| 08 | Train | 539 | Perfect | 0 | 1 | 0 | 44.0000 |
| 09 | Test | 2547 | Perfect | 2 | 1 | 2 | 48.0000 |
| 10 | Test | 1864 | Perfect | 2 | 0.5 | 4 | 49.5000 |

Tổng 10,573 bước replay thành công; mọi level `terminated=True`, `truncated=False`, `deaths=0`. Log offline và native trùng nội dung, giữ một bản tại `results/environment_validation/native_episode_results.json`; log pytest: `results/environment_validation/test_log.txt`; hash map/config/engine: `results/environment_validation/source_integrity.json`.

## 4. Lỗi phát hiện và khắc phục
- Test thang level 7 tìm pressure button nhưng map dùng lever (StopIteration): sửa fixture và action đúng; không đổi map/physics.
- Prototype cũ không có Gymnasium action/observation space và trả action dict: bổ sung API tập trung mới, giữ prototype cũ cho code legacy.
- Adapter reward ban đầu chỉ có gem/exit/death/terminal: thêm detector A1/S1/S2/O3 có whitelist, causal checks và lịch sử nhận thưởng một lần; thêm test activation không trả thưởng, actual passage/arrival mới trả thưởng và không lặp.
- Task 1 hard yêu cầu gray nhưng V3 không có: chọn mode tương thích minh bạch và strict mode từ chối; chưa được chủ dự án phê duyệt.
- Route graph chưa có: dùng fallback progress=0 được quy định trong Task 1. Không tuyên bố fully shaped reward.

## 5. Phạm vi chưa nghiệm thu
- Native `check_env()` và Pygame.Rect: phải chạy `scripts/environment_validation/native_verify.py` với dependency thật.
- Detector bảo thủ chỉ nhận các outcome đã định nghĩa; có thể bỏ sót một số cơ chế phối hợp/đường đi hợp lệ. Graph tiến độ và cơ chế ngoài V3 chưa triển khai.
- Headless RL không được chứng minh frame-identical với GUI. Observation chưa chứa toàn bộ detector history; chưa chứng minh Markov.
- Không đánh giá RL training, difficulty thực nghiệm, tỷ lệ thắng policy hoặc chống mọi exploit. 10/10 là scripted replay.

## 6. Tái lập
Chạy từ thư mục `fireboy_watergirl`:
```bash
python -m pip install -r configs/gymnasium_environment/requirements-environment.txt
python scripts/environment_validation/native_verify.py
```
Native script chạy pytest (gồm checker chính thức), checker tất cả 10 map, replay và smoke. Output tại `results/environment_validation/native_test_log.txt`, `results/environment_validation/native_episode_results.json`, `results/environment_validation/native_summary.json` nếu chạy thành công. Không dùng bản offline để nghiệm thu native.

Chỉ để tái lập offline logic test (không xác nhận Gymnasium):
```bash
python scripts/environment_validation/offline_verify.py
```

## 7. Kết luận
Đã có đủ 10 loại sản phẩm Task 3, chạy được logic môi trường, replay và reward các cơ chế chính. Nghiệm thu cuối cần native checker PASS và thống nhất hard/gray + chính sách progress/milestone. Không nên công bố đầy đủ benchmark hoặc train chính thức trước khi chốt các giới hạn đó.

---

# Native Gymnasium Verification

**Verification date:** 2026-12-02

## 1. Execution Environment

| Component | Version |
|---|---|
| Python | 3.13.5 |
| Gymnasium | 1.4.0 |
| Pygame | 2.6.1 |
| NumPy | 2.3.3 |
| Pytest | 9.1.1 |
| PyYAML | 6.0.3 |
| Backend | Native Gymnasium + Pygame.Rect |
| Platform | Windows PowerShell |

## 2. Verification Results

| Verification | Result | Status |
|---|---|---|
| Unit tests | 67/67 passed | PASS |
| Unit test execution time | 2.61 seconds | PASS |
| Pytest exit code | 0 | PASS |
| Gymnasium check_env() | 10/10 levels | PASS |
| Scripted episode replay | 10/10 levels | PASS |
| Random-action smoke tests | 30/30 | PASS |
| Expected vs. actual replay steps | 10/10 matched | PASS |
| Deaths during successful replays | 0 | PASS |

## 3. Episode Results

| Level | Expected steps | Actual steps | Team return | Grade |
|---|---:|---:|---:|---|
| 01 | 410 | 410 | 45.00 | Perfect |
| 02 | 320 | 320 | 36.80 | Good |
| 03 | 197 | 197 | 44.00 | Perfect |
| 04 | 406 | 406 | 45.50 | Perfect |
| 05 | 441 | 441 | 45.00 | Perfect |
| 06 | 2449 | 2449 | 47.50 | Perfect |
| 07 | 1400 | 1400 | 42.33 | Good |
| 08 | 539 | 539 | 44.00 | Perfect |
| 09 | 2547 | 2547 | 48.00 | Perfect |
| 10 | 1864 | 1864 | 49.50 | Perfect |

All scripted replays ended with:

- success = True
- terminated = True
- truncated = False
- deaths = 0

All 10 levels reproduced the expected episode lengths. These results demonstrate environment functionality and reproducibility of scripted trajectories, not the performance of trained RL agents.

## 4. Warnings and Remaining Limitations

- Observation space uses infinite lower and upper bounds, resulting in two non-blocking Gymnasium warnings.
- Progress reward remains zero because the route graph has not been implemented.
- Gray-first reward is not applicable to the current V3 levels.
- Levels 05–10 use the v3_no_gray reward compatibility mode.
- Retry reward is supported by the reward engine, but the retry action has not been implemented.
- Cooperation detectors may not cover all valid cooperation scenarios.
- Native verification was conducted using Windows Python. Native WSL execution has not been independently verified.

## 5. Verification Artifacts

All native verification artifacts are stored in results/environment_validation/:

- native_console_log.txt: Complete verification console output.
- native_test_log.txt: Unit test results.
- native_summary.json: Verification summary.
- native_episode_results.json: Detailed episode results.

## 6. Final Acceptance

The Fireboy and Watergirl environment successfully passes native Gymnasium API verification, unit testing, scripted episode replay, and random-action smoke testing.

All 10 V3 levels can be initialized, executed, and completed through scripted trajectories.

The environment is ready for subsequent RL integration, subject to the documented reward and observation limitations. These limitations should be reviewed before formal policy training.

**Task 3 final status: PASS WITH LIMITATIONS.**

## Bổ sung — Native Linux verification (02/12/2026)

Kết quả lưu trong `results/environment_validation/native_summary.json` và `native_test_log.txt`: Python 3.10.22 (đường dẫn log Linux), Gymnasium 1.4.0, Pygame 2.6.1, NumPy 1.26.4, pytest 9.2.0, PyYAML 6.0.4. 67 tests PASS, 2 warnings về observation bounds, 0.43 giây; pytest exit code 0; checker 10/10, replay 10/10, smoke 30/30. Đây là lần chạy native bổ sung, không xóa báo cáo Windows trước đó. Trạng thái vẫn PASS WITH LIMITATIONS; các giới hạn reward không thay đổi.

Historical reorganization and repository regression logs were byte-identical; the canonical copy is [repository_regression_log.txt](../../results/environment_validation/repository_regression_log.txt). The duplicate was removed from main; no test evidence was discarded.

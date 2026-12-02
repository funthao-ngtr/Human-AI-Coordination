# Task 4 — Human-Human demonstrations: offline-first, automatic upload

## 1. Phạm vi

Patch bổ sung cho `funthao-ngtr/Human-AI-Coordination`, thư mục `fireboy_watergirl/` trên branch `main` tại thời điểm đọc source. Giải nén **nội dung** ZIP vào chính thư mục `fireboy_watergirl/`. Không chép đè toàn bộ repository bằng ZIP này: đây là patch bổ sung, cần source hiện tại của Task 1–3. Không sửa `environment/`, `game_engine/`, map hoặc reward baseline. GUI thu thập riêng dùng trực tiếp `environment.FireWaterEnv`, không chạy vòng lặp vật lý/skip-level/logger sự kiện cũ của `game_engine/main.py`.

- Level 01–08: train và là các level duy nhất được mở cho Human-Human collection. Level 09–10: held-out test cho AI evaluation; client không cho chơi/ghi HH và server từ chối upload. Native verification vẫn kiểm thử cả 10 level trong thư mục tạm, không upload.
- Fireboy: Left/Right/Up. Watergirl: A/D/W. Joint action theo đúng `environment/actions.py`: `[fire,water]`, 0=IDLE, 1=LEFT, 2=RIGHT, 3=JUMP, 4=LEFT_JUMP, 5=RIGHT_JUMP.
- Observation: 1.952 float32/agent, lưu nguyên giá trị từ môi trường; state schema version 2. Tốc độ mục tiêu 60 physics ticks/s, max_steps=3600 như Task 3; thời gian thực có thể dài hơn nếu máy chậm hoặc mất focus. Không thay đổi episode horizon.
- Practice chỉ level 01–08, lưu local, không gửi server. Episode chính thức thành công, chết hoặc timeout đều hợp lệ về cấu trúc. Bỏ ngang/restart/quit được lưu riêng khi export (`quarantine`). File chưa đóng do crash/mất điện vẫn ở `partial/`, không tự gửi.
- 10 cặp × 3 lượt × 8 level = 240 episode train dự kiến; pilot 2 cặp × 2 lượt × 8 level = 32. Đây là mục tiêu đề xuất, chưa phải dữ liệu đã thu. Nên phân công mã P001...P020, không nhập tên thật; dùng cùng mã cho mỗi người khi đổi vai. Chỉ bắt đầu nếu cả hai đồng ý ghi gameplay và upload. Giải thích quyền từ chối/dừng và cách liên hệ người phụ trách để yêu cầu xóa dữ liệu. Không ghi hình/âm thanh/keystroke ngoài game. Không đưa data hoặc secret lên GitHub.
- Chơi theo quy trình thống nhất: practice trước ở train; mỗi level 3 lượt chính thức, lưu cả thất bại; đổi vai ở một số lượt theo kế hoạch, ví dụ lượt 2 đổi vai. Không cho xem scripted solutions. Train/test tách theo level, không hàm ý unseen human partners. Nếu cần validation, chia theo pair trong 8 level train. Không chọn hyperparameter, checkpoint, preprocessing statistics, hoặc fine-tune bằng level 09–10.

## 2. File mới

| File | Vai trò |
|---|---|
| `collect_human_data.py` | GUI Human-Human, đăng ký mã, consent, chọn level, đổi vai, practice, episode menu. |
| `src/firewater/collection.py` | Per-tick recorder, schema validator, durable queue, HTTPS client. |
| `scripts/human_data_collection/serve_collection.py` | Write-only HTTP API; triển khai public sau TLS proxy. SQLite idempotent by UUID + checksum. |
| `scripts/human_data_collection/export_dataset.py` | Xuất SQLite thành train/quarantine + manifest (test phải bằng 0 với DB mới). |
| `scripts/human_data_collection/native_verify.py` | Native integration/replay/renderer smoke trên 10 scripted traces Task 2, lưu temporary data, không upload. |
| `tests/test_human_data_collection.py` | Offline recorder / split / timeout / HTTP / retry / dedup / export tests. |
| `configs/human_data_collection/collector.example.json` | Mẫu cấu hình, chưa có URL/token thật. |
| `PLAY_HUMAN_COLLECTOR.bat`, `SYNC_HUMAN_DATA.bat` | Chạy trên máy Windows đã cài Python/deps. |
| `BUILD_HUMAN_COLLECTOR.bat` | Tạo Windows onedir release bằng PyInstaller, chưa build trong môi trường ChatGPT. |
| `deploy/task4/` | Docker + Caddy + persistent SQLite volume, mẫu cấu hình secret. |

## 3. Kiểm thử trên máy Windows trước khi gửi game

Mở PowerShell tại thư mục `fireboy_watergirl/` (có `environment/` và `game_engine/`).

```powershell
py -3 -m pip install -r configs/human_data_collection/requirements-collection.txt
py -3 -m pytest -q tests/test_human_data_collection.py
py -3 scripts/human_data_collection/native_verify.py
```

Script native kiểm tra renderer không làm biến đổi trạng thái lúc khởi tạo, ghi đầy đủ các scripted trajectories và replay lại state/obs/action/reward/termination. Không dùng scripted trajectories làm human data. Không chạy tiếp pilot nếu native test FAIL. Sau đó cần chơi thử thực tế bằng GUI, kiểm tra phím nhảy kết hợp di chuyển, cả hai phím cùng lúc, death, timeout, practice, retry, và kiểm tra level 9–10 không xuất hiện/không chọn được. Mức 60 giây có thể khó với người mới; pilot để xác định có cần sửa horizon hay không. Không âm thầm thay horizon giữa các lượt hoặc thay chỉ ở test.

### 3.1. Server local thử nghiệm (không cần thuê server)

Trong PowerShell 1, tại thư mục `fireboy_watergirl/`:

```powershell
$token = py -3 -c "import secrets; print(secrets.token_urlsafe(32))"
$env:FIREWATER_UPLOAD_TOKEN = $token
@{upload_url='http://127.0.0.1:8080/v1/episodes'; upload_token=$token; allow_http_local=$true; build_id='task4-local-pilot'} | ConvertTo-Json | Set-Content -Encoding UTF8 configs/human_data_collection/collector.json
py -3 scripts/human_data_collection/serve_collection.py --host 127.0.0.1 --port 8080 --db server_data/pilot.sqlite3
```

Trong PowerShell 2 tại cùng thư mục:

```powershell
py -3 collect_human_data.py --data-root "$env:TEMP\firewater-task4-pilot"
```

1. Nhập mã P001 và P002, đồng ý consent, chọn Level 1, chơi một lượt chính thức. Quan sát `Pending` giảm và `Sent` tăng. Kiểm tra không thể chọn level 9 hoặc 10.
2. Dừng server (Ctrl+C ở terminal 1), chơi thêm, kiểm tra Pending tăng. Mở lại server bằng cùng lệnh và cùng token đã lưu trong terminal 1. Game đang mở sẽ retry tự động; nếu đóng thì mở lại hoặc chạy `--sync-only` với cùng `--data-root`.
3. Không dùng data pilot này làm dữ liệu huấn luyện chính thức. Thư mục và database pilot tách riêng khỏi production.

Xuất dữ liệu local để kiểm tra:

```powershell
py -3 scripts/human_data_collection/export_dataset.py --db server_data/pilot.sqlite3 --out data/human_human/pilot
```

Lưu ý: `127.0.0.1` chỉ truy cập được trên máy chạy server. Không gửi cấu hình này cho người chơi ở xa. Không dùng URL HTTP public hoặc vô hiệu hóa TLS.

## 4. Triển khai server thật để bạn bè upload từ xa

Cần một máy chủ chạy liên tục có kết nối public, DNS hostname trỏ về máy chủ, và cổng 80/443 mở. Có thể dùng VPS Linux của m hoặc máy chủ được cấp. Không dùng GitHub làm API nhận dataset, không cung cấp PAT/SSH key cho người chơi. Chi phí/tài khoản hosting và tên miền do chủ dự án quyết định. Patch không tự tạo VPS, tên miền, hoặc triển khai cloud.

### 4.1. Phương án Docker Compose + HTTPS tự động bằng Caddy

Đưa source project đã thêm patch lên máy chủ, cài Docker Engine + Compose plugin theo hệ điều hành. Từ thư mục `fireboy_watergirl/` trên máy chủ:

```bash
cp deploy/task4/.env.example deploy/task4/.env
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
```

Sửa `deploy/task4/.env`: `COLLECTOR_DOMAIN` là hostname thật (không có https://), `FIREWATER_UPLOAD_TOKEN` là chuỗi bí mật vừa tạo. Không commit file .env. Bảo đảm DNS và firewall trước khi chạy:

```bash
docker compose --env-file deploy/task4/.env -f deploy/task4/compose.yaml up -d --build
```

Kiểm tra `https://<hostname-thật>/health` trả về `{"status":"ok"}`. Chỉ dùng endpoint `https://<hostname-thật>/v1/episodes` ở client. Caddy proxy HTTPS vào server nội bộ. Không publish port 8080. SQLite nằm trong volume `collector_data` (không chạy `down -v` nếu muốn giữ dữ liệu). Theo dõi disk, log lỗi, quota; giới hạn 32 MiB compressed/episode, tối đa 4 request xử lý đồng thời. Shared token chỉ cấp quyền upload, không cấp quyền đọc; vẫn phải giữ kín, giới hạn người tham gia và có khả năng rotate. Với triển khai công khai quy mô lớn, thêm rate-limit, giám sát, quota, sao lưu định kỳ và enrollment token per participant.

### 4.2. Cấu hình client production

Trên máy build Windows, tạo `configs/human_data_collection/collector.json` từ mẫu (file đã có ignore) và điền:

```json
{
  "upload_url": "https://HOSTNAME_THAT/v1/episodes",
  "upload_token": "TOKEN_UPLOAD_CUA_PROJECT",
  "allow_http_local": false,
  "build_id": "task4-v2-train-only"
}
```

Thay cả 2 placeholder bằng giá trị thật; token phải trùng với server. `build_id` nên là version/commit của bản collector đã freeze. Không commit token, không đăng file cấu hình lên public GitHub. Token có thể được đọc từ bản phát hành gửi người chơi: đây là write-only token, tuyệt đối không dùng chung admin password hoặc cloud credentials. Dùng database và data-root riêng cho pilot và production; nếu từng chạy thử bằng default data-root, kiểm tra queue cũ trước khi đổi endpoint.

### 4.3. Đóng gói gửi bạn bè

Chạy `BUILD_HUMAN_COLLECTOR.bat` trên Windows. PyInstaller tạo `dist/FireWaterCollector/` và copy file config (nếu tồn tại) ra cạnh EXE. Test chính bản EXE, kiểm tra network và upload thành công trước khi phát hành. Nén **toàn bộ** thư mục `dist/FireWaterCollector/` thành ZIP, không chỉ gửi EXE. Người chơi giải nén và mở `FireWaterCollector.exe` (không cần cài Python nếu bản build đã chạy được). Nếu không build EXE, có thể gửi source cho máy đã cài dependencies và chạy `PLAY_HUMAN_COLLECTOR.bat`.

Không phát hành nếu giao diện báo `LOCAL ONLY`. Nếu người chơi offline, app giữ dữ liệu local, retry khi đang mở hoặc lần mở sau. Sau lượt cuối, yêu cầu chờ `Pending 0` khi có mạng rồi thoát; nếu vẫn pending thì mở lại game sau khi có mạng. Không có OS background agent tự upload khi game đã đóng. Có thể dùng `FireWaterCollector.exe --sync-only` từ terminal trong thư mục release. Không xóa thư mục dữ liệu local cho đến khi xác nhận server nhận đủ.

### 4.4. Thu dữ liệu về máy quản lý

Tại thư mục project trên máy chủ:

```bash
docker compose --env-file deploy/task4/.env -f deploy/task4/compose.yaml exec server python scripts/human_data_collection/export_dataset.py --db /data/episodes.sqlite3 --out /data/export
docker compose --env-file deploy/task4/.env -f deploy/task4/compose.yaml cp server:/data/export ./data/human_human
```

Sau đó tải thư mục export về máy cá nhân qua SSH/SFTP hoặc phương tiện riêng tư của m. Không mở API đọc dữ liệu công khai. Có thể lưu bản sao dataset theo ngày trên ổ đĩa riêng. Sao lưu SQLite nhất quán khi server đang chạy bằng SQLite backup API, không chỉ copy riêng file database khi WAL đang hoạt động. Thiết lập quyền truy cập hạn chế và thời hạn lưu dữ liệu.

## 5. Schema và cách đọc dataset

Mỗi file `trajectory.jsonl.gz` là một episode hoàn chỉnh: header (initial state/observation + metadata), N transition rows, footer (kết quả). Với row t, state/observation trước action lấy từ header nếu t=0, hoặc `next_state` / `next_observation` của row t−1. Mọi state boundary từ 0 đến N được lưu; observation không bị suy ra từ ảnh. Không lặp lại cả state trước và sau trên mỗi row để tránh tăng dung lượng.

```python
import gzip, json

def iter_transitions(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        h = json.loads(next(f))
        s, o = h['state'], h['observation']
        for line in f:
            row = json.loads(line)
            if row['type'] == 'footer':
                break
            yield {'state': s, 'observation': o, 'action': row['action'],
                   'reward': row['reward'], 'next_state': row['next_state'],
                   'next_observation': row['next_observation'],
                   'terminated': row['terminated'], 'truncated': row['truncated']}
            s, o = row['next_state'], row['next_observation']
```

Mỗi episode có metadata: UUID episode, session, mã người chơi theo vai, pair ID ổn định khi đổi vai, level, split, attempt, n steps, team return, success, grade, termination/truncation, end reason, wall-clock duration, version. Reward là scalar team reward của env, không cộng gấp đôi `agent_rewards`. Thông tin reward breakdown lưu ở từng transition.

Server kiểm tra gzip/size/SHA-256/UUID/split/consent/timestep/action IDs/shape và giá trị obs/outcome/return/footer; nhận một bản mỗi UUID + SHA-256. ACK gửi sau khi commit SQLite. Nếu mất ACK, gửi lại cùng payload không tạo bản trùng. Nếu UUID giống nhưng checksum khác, server từ chối, file giữ pending để điều tra. Đây là validation cấu trúc, không chứng minh người thật đã chơi hoặc từng state có dynamics hợp lệ; có thể replay các trajectory nghi ngờ bằng engine đúng version. Không tự sửa/gắn nhãn trajectory thất bại thành thành công.

```text
server_data/episodes.sqlite3  # trên server
export/
  train/level_01/<uuid>/trajectory.jsonl.gz + metadata.json
  ...
  train/level_08/...
  quarantine/train/...       # bỏ ngang/lỗi session
  dataset_manifest.csv
  collection_summary.json
```

Local Windows mặc định: `%LOCALAPPDATA%\FireWaterResearch\task4\` với `pending/`, `sent/`, `practice/`, `partial/`. `sent` vẫn chứa bản local đã ACK, không bị xóa. Nếu app mất điện khi đang ghi, file `partial` có thể không giải nén hoàn chỉnh; không xem là trajectory hợp lệ. Chỉ xóa data khi đã có bản sao và theo thỏa thuận với người tham gia.

## 6. Tiêu chí nghiệm thu và giới hạn hiện tại

- Task 4.1: thiết kế phạm vi, kịch bản gameplay, số lượng và tiêu chí trajectory: đã xây dựng.
- Task 4.2: code recorder/GUI/queue/server/export và script build: đã viết. Kiểm thử logic và HTTP loopback bằng dữ liệu tổng hợp: xem `test_report.md`.
- Chưa nghiệm thu GUI native, physics/render parity hoặc PyInstaller trên Windows. GUI collection mới dùng sprite/object render hiện có, không giữ toàn bộ animation, hints, nút skip và ceremony của GUI cũ. Physics/reward của Task 3 không sửa. Task 3 report trước đó vẫn ghi reward compatibility/horizon limitations; không xem patch này là sửa xong Task 3.
- Chưa triển khai server thật, chưa có endpoint/token thật, chưa thu human data. Không có quyền ghi GitHub hiện tại (403 khi tạo branch); áp dụng patch thủ công và tự review commit.
- Sau native test, local pilot, HTTPS deployment, test bản EXE, và pilot người thật mới đánh dấu công cụ thu thập sẵn sàng. Sau khi nhận đủ dữ liệu mới đánh dấu hoàn thành thu thập.

# HƯỚNG DẪN QUẢN LÝ VÀ TRUY XUẤT DATA — FIREBOY & WATERGIRL

**Task 4 | Human-Human Collection | Railway + SQLite + Windows EXE**

## 1. Trạng thái tại thời điểm cập nhật

- Đã kiểm thử server local, lưu offline và gửi lại khi mở game; export Railway đã xác nhận 2 episode hợp lệ, cả 2 thành công, test = 0.
- Bản EXE Windows Python 3.13.5 đã build bằng môi trường riêng; giao diện chỉ mở level 01–08 và báo Sent 1 / Pending 0 sau kiểm thử. Episode EXE chưa được đối chiếu trực tiếp bằng snapshot Railway mới.
- ZIP đã tạo: `C:\Users\Thao\FireWaterBuild\Fireboy_Watergirl_Human_Collection.zip`, khoảng 26,7 MB.
- Chưa kiểm thử ZIP trên máy/mạng khác và tính bền vững sau redeploy. Chưa thu đủ dữ liệu chính thức. Token từng bị lộ; cần đổi trước phát hành rộng, cập nhật client và kiểm thử lại. Không coi dữ liệu pilot là dữ liệu chính thức.

## 2. Kiến trúc và vị trí lưu trữ

```text
Game EXE Windows → queue local → HTTPS POST /v1/episodes
                                → Railway SQLite /data/episodes.sqlite3
                                → SQLite backup → Railway CLI download
                                → export_dataset.py → dataset trên WSL
```

| Hạng mục | Giá trị |
|---|---|
| Railway project | blissful-bravery |
| Environment | production |
| Service | Human-AI-Coordination |
| URL | https://human-ai-coordination-production.up.railway.app |
| Upload | /v1/episodes |
| Health | /health |
| Volume | human-ai-coordination-volume, mount /data, 500 MB |
| Database Railway | /data/episodes.sqlite3 |
| Project WSL | /home/phowrgaf/Human-AI-Coordination/fireboy_watergirl |
| Conda | firewater-task4 |
| Database pilot local | server_data/pilot.sqlite3 |
| Snapshot Railway đã tải | server_data/railway/episodes.sqlite3 |
| Export Railway pilot | data/human_human/railway_pilot/ |
| Cấu hình client Railway WSL | configs/human_data_collection/collector.railway.json |
| Kho local Windows người chơi | %LOCALAPPDATA%\FireWaterResearch\task4\ |

Railway nhận dữ liệu độc lập với laptop; không cần bật WSL hoặc terminal local trong lúc bạn bè chơi. Service phải online. Theo dõi quota và thời hạn trial (lúc triển khai hiển thị 30 ngày hoặc $5); không giả định server miễn phí vô hạn. Không xóa volume. Dữ liệu local gồm pending, sent, practice, partial; sent vẫn giữ bản sao đã ACK, practice không gửi, partial có thể không hoàn chỉnh.

## 3. Chuẩn bị và phát hành

Chỉ thu level 01–08. Level 09–10 dành cho held-out AI evaluation, không dùng để train, validation, tuning hoặc tính preprocessing statistics. Phân 15 cặp độc lập (30 người), mỗi cặp hai vòng đổi vai, 8 level/vòng, một SUCCESS mỗi ô: 15 × 2 × 8 = 240 episode thành công mục tiêu. Hai vai của cùng cặp không tạo thành hai cặp độc lập. Lưu thất bại hợp lệ, không tính vào chỉ tiêu success; aborted đưa vào quarantine.

| Cặp | Hai mã người chơi |
|---|---|
| 01 | P001, P002 |
| 02 | P003, P004 |
| 03 | P005, P006 |
| 04 | P007, P008 |
| 05 | P009, P010 |
| 06 | P011, P012 |
| 07 | P013, P014 |
| 08 | P015, P016 |
| 09 | P017, P018 |
| 10 | P019, P020 |
| 11 | P021, P022 |
| 12 | P023, P024 |
| 13 | P025, P026 |
| 14 | P027, P028 |
| 15 | P029, P030 |

Cấp mã riêng, không tái sử dụng giữa các cặp; mã PILOT001/PILOT002 chỉ dành cho kiểm thử. Gửi riêng ZIP và hướng dẫn người chơi, không gửi source, database hay SSH key. Ghi nhận đồng ý của cả hai; lưu danh sách liên hệ riêng nếu cần. Thử giải nén ZIP và chạy trên máy Windows/mạng khác bằng mã pilot; xác nhận upload bằng snapshot mới. Sau đó thử redeploy không xóa volume, tải snapshot mới, đối chiếu UUID/checksum các episode trước và sau. Chỉ phát hành chính thức khi các kiểm thử này đạt.

## 4. Kết nối Railway từ laptop (Terminal 2 — WSL)

Nếu đang ở PowerShell Windows, trước tiên chạy `wsl -d Ubuntu-22.04`. Sau đó:

```bash
cd /home/phowrgaf/Human-AI-Coordination/fireboy_watergirl
conda activate firewater-task4
source "$HOME/.railway/env"
railway status
curl -fsS https://human-ai-coordination-production.up.railway.app/health
```

Health mong đợi `{"status":"ok"}`. Health không chứng minh upload hoặc database còn nguyên.

Nếu chưa cài CLI (máy hiện tại đã cài 5.77.1): `bash <(curl -fsSL railway.com/install.sh)`; nhập `yes`, sau đó source env như trên. Nếu hết phiên đăng nhập, chạy `railway login --browserless`, xác thực trên trình duyệt. Nếu mất liên kết:

```bash
railway link --project blissful-bravery --environment production --service Human-AI-Coordination
```

SSH key hiện đã được đăng ký. Nếu mở terminal mới và agent không có key:

```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/firewater_railway
railway ssh keys list
railway service files list /data
```

Nhập passphrase khi được hỏi. Nếu máy quản lý mới chưa có key, tạo key mới bằng `ssh-keygen -t ed25519 -C "firewater-railway" -f ~/.ssh/firewater_railway` (không ghi đè key hiện có), đăng ký public key bằng `railway ssh keys add --key ~/.ssh/firewater_railway.pub --name "FireWater Laptop"`, rồi nạp agent. Không chia sẻ private key.

## 5. Tải database và export dataset (mỗi lần lấy dữ liệu mới)

### 5.1. Tạo snapshot nhất quán trên server

Terminal 2:

```bash
railway ssh
```

Khi dấu nhắc chuyển thành `root@...:/app#`, chạy trên Railway:

```bash
python -c 'import sqlite3; src=sqlite3.connect("file:/data/episodes.sqlite3?mode=ro",uri=True); dst=sqlite3.connect("/tmp/episodes_backup.sqlite3"); src.backup(dst); dst.close(); src.close(); print("PASS: Database backup created")'
exit
```

Không copy riêng SQLite gốc đang ghi vì có thể thiếu WAL. Snapshot chỉ chứa dữ liệu đã commit tại thời điểm backup. Không chạy đồng thời nhiều phiên backup dùng cùng tên file tạm.

### 5.2. Tải xuống WSL và kiểm tra

Sau khi đã trở về dấu nhắc `(firewater-task4)`:

```bash
STAMP=$(date +%Y%m%d_%H%M%S)
mkdir -p server_data/railway
DB="server_data/railway/episodes_${STAMP}.sqlite3"
OUT="data/human_human/railway_${STAMP}"
railway service files download /tmp/episodes_backup.sqlite3 "$DB" && 
python -c 'import sqlite3,sys; c=sqlite3.connect(__import__("pathlib").Path(sys.argv[1]).resolve().as_uri()+"?mode=ro",uri=True); r=c.execute("PRAGMA integrity_check").fetchall(); print(r); assert r==[("ok",)]' "$DB" && 
python scripts/human_data_collection/export_dataset.py --db "$DB" --out "$OUT"
```

Dùng tên theo thời gian để không ghi đè snapshot trước. Nếu download hoặc integrity check lỗi, dừng và xử lý trước khi export. Mở thư mục:

```bash
cat "$OUT/collection_summary.json"
explorer.exe "$(wslpath -w "$PWD/$OUT")"
```

`test.valid`, `test.success`, `test.aborted` đều phải bằng 0. Summary đếm tất cả episode trong snapshot, bao gồm pilot, chưa phải số chính thức.

## 6. Cấu trúc dữ liệu và cách đọc

```text
railway_YYYYMMDD_HHMMSS/
  train/level_01/<episode_id>/
    trajectory.jsonl.gz
    metadata.json
  ... level_08 (nếu có dữ liệu)
  quarantine/train/level_XX/<episode_id>/
    trajectory.jsonl.gz
    metadata.json
  dataset_manifest.csv
  collection_summary.json
```

Manifest một dòng/episode gồm UUID, session, pair, fire_id, water_id, level, attempt, steps, team_return, valid, success, end_reason, grade, timestamps, build_id, schema, checksum và path. Trajectory gzip JSON Lines gồm header (state/observation ban đầu), từng transition và footer. Observation 1952 float32 mỗi agent khi ghi từ môi trường; JSON lưu giá trị số. Joint action `[fire, water]`: 0 IDLE, 1 LEFT, 2 RIGHT, 3 JUMP, 4 LEFT_JUMP, 5 RIGHT_JUMP. Reward là team scalar, không cộng đôi agent rewards.

```python
import gzip, json

def iter_transitions(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        header = json.loads(next(f))
        state, obs = header['state'], header['observation']
        for line in f:
            row = json.loads(line)
            if row['type'] == 'footer':
                break
            yield dict(state=state, observation=obs, action=row['action'],
                       reward=row['reward'], next_state=row['next_state'],
                       next_observation=row['next_observation'],
                       terminated=row['terminated'], truncated=row['truncated'])
            state, obs = row['next_state'], row['next_observation']
```

Server ACK sau commit, dùng UUID và checksum để chống duplicate khi retry. Export kiểm tra SHA-256 của payload. Validation cấu trúc không chứng minh người thật đã chơi hay dynamics hợp lệ; replay các episode nghi ngờ bằng đúng phiên bản environment.

## 7. Tách dữ liệu chính thức và theo dõi chỉ tiêu

Dùng allowlist 15 cặp được cấp mã, thay vì chỉ loại mã PILOT (có thể còn mã thử khác). Chạy khối sau trong cùng Terminal 2 sau export. Script tạo manifest riêng trỏ đến trajectory trong snapshot gốc, và báo ô còn thiếu. Không xóa hoặc thay đổi database gốc. Chỉ tính episode valid + success, đủ cả hai hướng vai trên từng level; lượt thành công dư không bù cho ô thiếu. Script giả định người chơi dùng đúng mã P001–P030 như bảng; nếu thay mã phải chỉnh allowlist.

```bash
python - "$OUT" <<'PY'
import csv, sys
from pathlib import Path
from collections import Counter
root = Path(sys.argv[1])
with (root/'dataset_manifest.csv').open(encoding='utf-8', newline='') as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)
assert all(r['split'] == 'train' and 1 <= int(r['level_id']) <= 8 for r in rows)
pairs = [(f'P{i:03d}', f'P{i+1:03d}') for i in range(1,31,2)]
expected = {(a,b,l) for p in pairs for a,b in (p,p[::-1]) for l in range(1,9)}
def key(r):
    return r['fire_id'], r['water_id'], int(r['level_id'])
def yes(v):
    return str(v).lower() in {'true','1'}
official = [r for r in rows if key(r) in expected]
valid = [r for r in official if yes(r['valid'])]
success = [r for r in valid if yes(r['success'])]
assert len({r['episode_id'] for r in rows}) == len(rows)
counts = Counter(key(r) for r in success)
for name, subset in [('official_manifest.csv',official),
                     ('official_valid_manifest.csv',valid),
                     ('official_success_manifest.csv',success)]:
    with (root/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(subset)
print('Official valid:',len(valid),'Success:',len(success))
print('Official quarantined:',len(official)-len(valid))
print('Coverage:',sum(counts[k]>0 for k in expected),'/',len(expected))
print('Excluded non-official:',len(rows)-len(official))
for i,p in enumerate(pairs,1):
    missing=[f'{a}/{b}:L{l:02d}' for a,b in (p,p[::-1]) for l in range(1,9) if not counts[a,b,l]]
    print(f'Pair {i:02d}: {16-len(missing)}/16', ', '.join(missing))
PY
```

Manifest chính thức giữ path tương đối với thư mục export hiện tại; phải giữ kèm snapshot trajectory, không di chuyển manifest riêng rồi giả định path còn đúng. Nếu cần validation, chia theo pair trong 8 level train để tránh overlap giữa hai vai của cùng cặp. Giữ thất bại valid cho phân tích, chọn success manifest nếu huấn luyện chỉ dùng demonstration thành công. Loại quarantine, practice, verification và pilot.

## 8. Xử lý lỗi và bảo mật

| Hiện tượng | Xử lý |
|---|---|
| Pending retry (URLError) | Kiểm tra Internet, health, mở lại game cùng máy/user; không xóa queue |
| HTTP 401 | Đối chiếu token Railway Variables và client; không in token ra log/chat |
| LOCAL ONLY | Kiểm tra collector.json cạnh EXE, endpoint HTTPS |
| No SSH keys found | Nạp SSH agent, kiểm tra đăng ký public key |
| Service offline | Kiểm tra Railway deployment, logs, quota/trial, volume; không xóa DB |
| ZIP không chạy | Giải nén lại toàn bộ, kiểm tra Windows 64-bit; báo lỗi cụ thể |

Token chỉ dùng upload, không phải admin credential; người nhận ZIP có thể đọc token. Vì token cũ đã lộ, nên rotate trước khi thu chính thức; cập nhật Railway Variables và mọi bản client đồng bộ, test upload lại. Không công khai ZIP, collector.json, token, SSH key, database, data người chơi hoặc .env lên GitHub. Không mở API đọc công khai. Lưu backup định kỳ ở nơi riêng, giới hạn quyền truy cập và theo dõi dung lượng volume; đo tăng trưởng từ pilot trước khi thu hàng loạt. Thống nhất thời hạn lưu và quy trình yêu cầu xóa trước thu; khi xóa phải xét server, export, backup và bản local. Không xóa tự phát dữ liệu gốc.

## 9. Build lại khi cần cập nhật client (Terminal 3 — Windows PowerShell)

Bản hiện tại đã build, không cần chạy lại nếu không thay đổi. Nếu chỉ đổi token thì cập nhật cấu hình client và ZIP, không cần rebuild EXE. Nếu sửa code, đồng bộ source đã kiểm tra từ WSL sang `C:\Users\Thao\FireWaterBuild` trước. Dùng môi trường sạch để tránh PyTorch/Matplotlib dư thừa.

```powershell
cd C:\Users\Thao\FireWaterBuild
py -3.13 -m venv .venv_build
.\.venv_build\Scripts\python.exe -m pip install gymnasium numpy pygame pyyaml pyinstaller
.\.venv_build\Scripts\python.exe -m PyInstaller `
  --noconfirm --clean --onedir --console --name FireWaterCollector `
  --add-data "game\levels;game\levels" `
  --add-data "game\rewards\reward_config.yaml;game\rewards" collect_human_data.py
Copy-Item .\configs\human_data_collection\collector.json .\dist\FireWaterCollector\collector.json -Force
.\dist\FireWaterCollector\FireWaterCollector.exe
```

Kiểm thử bằng mã pilot, upload và xuất snapshot để đối chiếu; đóng game rồi nén:

```powershell
Compress-Archive -Path .\dist\FireWaterCollector -DestinationPath .\Fireboy_Watergirl_Human_Collection.zip -Force
Get-Item .\Fireboy_Watergirl_Human_Collection.zip | Select-Object Name,Length
explorer.exe /select,"C:\Users\Thao\FireWaterBuild\Fireboy_Watergirl_Human_Collection.zip"
```

Chỉ gửi ZIP, không gửi cả FireWaterBuild. Nếu cần đồng bộ thủ công trên máy người chơi (game đã đóng), mở PowerShell tại thư mục EXE và chạy `.\FireWaterCollector.exe --sync-only` bằng cùng tài khoản Windows.

## 10. Checklist nghiệm thu

- [x] Local collector, server, export và offline/reopen retry.
- [x] Railway public HTTPS, SSH, backup/download/export 2 episode pilot.
- [x] Windows EXE và ZIP 26,7 MB; client báo sync thành công.
- [ ] Đối chiếu episode EXE trong database Railway mới.
- [ ] ZIP chạy và upload trên máy/mạng khác.
- [ ] Database giữ nguyên sau redeploy (so UUID/checksum).
- [ ] Xử lý token đã lộ, hướng dẫn/consent và cấp mã chính thức.
- [ ] Thu đủ 240 ô success (15 cặp × 2 vai × 8 level), test = 0.
- [ ] Backup, kiểm tra dữ liệu và freeze dataset chính thức.

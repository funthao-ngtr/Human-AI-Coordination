# Task 3 — Thiết kế môi trường Gymnasium Fireboy & Watergirl

## 1. Phạm vi
Môi trường headless cho 10 level V3, lấy đúng cấu hình JSON Task 2. Hai nhân vật điều khiển đồng thời, một reward nhóm. API Gymnasium tập trung (centralized joint-action); không phải PettingZoo ParallelEnv hay API RLlib multi-agent. Bản prototype `environment/firewater_env.py` được giữ để tương thích code cũ; huấn luyện mới phải import `environment.env.FireWaterEnv`.

## 2. True state
`info['true_state']` / `get_true_state()` trả về snapshot Python độc lập chứa schema v2, level, kích thước thế giới, step, trạng thái kết thúc, số chết và agent chết; vị trí/hộp va chạm/vận tốc/trạng thái tiếp đất/giữ nút nhảy/exit của từng player; platform, hazard, button, lever, door, elevator, flower, goal, target modes; lịch sử reward (milestone đã nhận, exit đã nhận, high-water progress) và lịch sử detector (tác giả lever, passage đang diễn ra, ride đang diễn ra). `level_id` xác định cấu hình tĩnh. Tọa độ pixel, gốc trên trái, x tăng sang phải, y tăng xuống dưới. Agent không bị khóa khi tới exit; phải cùng lúc chạm exit đúng màu.

## 3. Observation
`spaces.Dict({'fire': Box(...), 'water': Box(...)})`, mỗi vector float32 dài 1952 (`8 + 2*12 + 128*15`), cùng quan sát thế giới, khác agent ID. Không đảm bảo Markov đầy đủ: history của detector nằm trong info, không toàn bộ trong vector; nếu cần dùng policy recurrent hoặc bổ sung encoder lịch sử. Không sử dụng info để huấn luyện nếu protocol chỉ cho observation.

| Block | Số feature | Thứ tự |
|---|---:|---|
| Header | 8 | ID fire=0/water=1, level/10, step/max_steps, width/2000, height/2000, ground_y/height, max_steps/3600, done |
| Player fire, water | 12 mỗi agent | rect x,y,w,h chia theo width/height, vx/5, vy/12.5, grounded, jump held, at goal, exit claimed, alive, input locked |
| Object | 15 mỗi object | rect chuẩn hóa, group/9, owner code/4, active hoặc collected, open fraction, start_y/height, end_y/height, required_players/2, on_direction, target slot, AND mode, milestone claimed |

Thứ tự group: platforms, hazards, buttons, levers, doors, elevators, crates, flowers, goals; giữ thứ tự JSON trong mỗi group. Owner code: any/none=0, fire=1, water=2, lava=3, acid=4. Target slot=(index đối tượng+1)/128; 0 nếu không có. Pad bằng zero đến 128 objects; map V3 mỗi control có tối đa một target. Không dùng padding như object thật. Box có cận vô hạn (mọi giá trị thực tế phải hữu hạn). Observation có thông tin level ID; train/test split phải được kiểm soát bên ngoài.

## 4. Action
`MultiDiscrete([6,6])`, thứ tự cố định `[fire, water]`. Mỗi agent: 0 idle, 1 left, 2 right, 3 jump, 4 left+jump, 5 right+jump. Một joint action mỗi physics tick; input ngoài phạm vi hoặc sai shape bị từ chối trước cập nhật. Nhảy chỉ khi grounded và không giữ jump từ tick trước. Hai người không chặn thân nhau trong prototype V3; phối hợp qua cơ chế môi trường. Không có action retry chủ động.

## 5. Dynamics và vòng đời
`reset(seed=..., options={'level_id':...})`: gọi Gymnasium reset, load JSON mới, khởi tạo players và toàn bộ reward/detector history. `step(action)`: validate action -> tăng tick -> snapshot detector -> di chuyển và va chạm ngang/dọc cả hai -> detector passage -> cập nhật button/lever -> elevator và carry -> door -> flower -> hazard/death -> exit/success -> reward engine -> observation/info. Dùng physics của RL prototype V3; chưa xác minh đồng nhất từng frame với GUI. One-life: một agent chết thì cả episode terminated; hai agent cùng đúng exit và không chết thì terminated; hết max_steps (3600 mặc định) và chưa terminal thì truncated. Terminal ưu tiên timeout. Phải reset trước bước đầu và sau terminal/truncated.

## 6. Reward integration
Tái sử dụng nguyên bản `game/rewards/rewards.py` và `reward_config.yaml`. Reward scalar trả về là R_team, `info['agent_rewards']` nhân bản cùng reward cho hai agent (không cộng lại thành team return). `info['reward_breakdown']` gồm tất cả thành phần.

- Gem đúng màu, exit đầu tiên, success, perfect, death theo Task 1. Death ưu tiên, bỏ thưởng dương tại transition chết. Timeout không bị coi là retry.
- `milestones.py` xác nhận A1 (đi bộ xuyên hồ đúng nguyên tố, grounded cùng cao độ), S1 (qua aperture cửa từ một phía sang phía đối diện trong khi partner cần thiết để duy trì activation), S2 (partner cần thiết để kích hoạt và rider được thang đưa từ start_y đến end_y liên tục), O3 (qua cửa do lever đã được kích hoạt và có actor attribution). Không trả thưởng chỉ vì chạm/đổi trạng thái công tắc. ID cố định mỗi hazard/door/elevator, thưởng tối đa một lần. Door điều khiển bằng button ưu tiên cooperation; door chỉ có lever là interaction. Detector bảo thủ, có thể bỏ sót đường nhảy, cửa còn mở do quán tính đóng, relay đổi supporter, rider lên giữa đường hoặc chuyến xuống; không khẳng định đầy đủ mọi causal pathway. Không có chain/seesaw/box/rock/launcher trong 10 map; chưa triển khai mechanics/detector đó.
- Route progress = 0 theo sparse fallback được nêu ở mục 4 của reward_design.md; không giả lập khoảng cách Euclidean hoặc dùng quỹ đạo test để xây graph. Cần graph độc lập nếu muốn đầy đủ shaping.
- Mâu thuẫn Task 1/2: map 5–10 HARD/SUPREME không có gray gem. Adapter mặc định `v3_no_gray`: điều kiện thắng theo V3, Good/Perfect theo đủ gem màu như normal. Không đổi trọng số, không thêm gray, không tự tuyên bố tương đương hard rule gốc. `strict_reward=True` từ chối reset các map này. Đây là lựa chọn tương thích cần chủ dự án chấp thuận trước khi freeze benchmark.

## 7. Usage
```python
from environment.env import FireWaterEnv
from gymnasium.utils.env_checker import check_env

env = FireWaterEnv(level_id=1, max_steps=3600)
obs, info = env.reset(seed=42)
obs, reward, terminated, truncated, info = env.step([2, 0])
assert env.observation_space.contains(obs)
check_env(FireWaterEnv(level_id=1), skip_render_check=True)
env.close()
```
Gymnasium `render()` không được triển khai (headless); checker bỏ phần render. Tập train 1–8, test 9–10; validation replay test chỉ dùng xác minh khả thi, tuyệt đối không đưa action trace vào training/tuning.

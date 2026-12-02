# Task 1 — Reward baseline: Fireboy and Watergirl

## 1. Scope and objective
Nguồn: Mechanics Design.pdf, pp. 1–11. Forest Temple only. Hai agent (fire, water) tối ưu shared team reward. Không thưởng hành động thô, không phạt idle hay thời gian. Đây là baseline thiết kế, chưa được tuning bằng RL.

## 2. Event specification
| Event / scenario | Điều kiện xác nhận bởi game adapter | Reward component |
|---|---|---|
| Left/Right/Jump/Idle | Không tự tạo tiến độ | 0 |
| A1 Specific Hazard | Vượt đường phù hợp nguyên tố và đến checkpoint an toàn | subgoal |
| S1 Door | Agent giữ button, partner thực sự qua cửa nhờ hỗ trợ | cooperation |
| S2 Elevator | Agent kích hoạt, partner đến vùng đích bằng elevator | cooperation |
| S3 Chain platform | Điều chỉnh tải trọng giúp partner hoặc vật thể cần thiết đến vị trí yêu cầu, có đóng góp của cả hai | cooperation |
| S4 Seesaw | Một agent nâng đầu kia, partner tiếp cận vùng đích | cooperation |
| S5 Assisted crossing | Partner qua hazard an toàn nhờ hỗ trợ thực tế | cooperation |
| O1 Box–Button | Box giữ button và giải quyết chướng ngại | interaction |
| O2 Rock–Button | Rock giữ button và giải quyết chướng ngại | interaction |
| O3 Lever | Trạng thái lever cần thiết được sử dụng để giải quyết chướng ngại | interaction |
| O4 Box climbing | Dùng box tiếp cận checkpoint cao hơn | interaction |
| O5 Rotating platform | Tiếp đất an toàn tại vùng mục tiêu | interaction |
| O6 Launcher activation | Bật launcher và sử dụng để tới vùng mục tiêu | interaction |
| O7 Launcher deactivation | Tắt launcher và đi xuống vùng mục tiêu | interaction |
| Gem | ID mới được thu thập đúng luật màu | gem |
| Exit | Đến đúng exit lần đầu | exit |
| Completion | Cả hai ở exit đúng, còn sống; hard cần gray | success |
| Perfect | Normal: tất cả gem; hard: ít nhất một gray | perfect |
| Death | Fire chạm water/acid; water chạm lava/acid; engine xác nhận alive=false | death |
| Retry | Retry chủ động hoặc engine xác nhận thất bại; hard thiếu gray khi cả hai tới exit | retry |

M1 chưa có mô tả cụ thể trong nguồn (p.6), không giả định thêm. Nếu một outcome thuộc nhiều loại milestone, gán một ID và một loại ưu tiên cooperation > interaction > subgoal; không tạo ba ID để thưởng cùng một outcome. Progress và milestone có thể đồng thời được tính vì là hai tín hiệu khác nhau.

## 3. Formula and weights
Tại transition t, r_fire = r_water = R_team. Nếu death: R=-30; nếu retry hoặc cả hai tới exit ở hard level thiếu gray: R=-10. Hai trường hợp này bỏ qua toàn bộ thưởng dương tại transition đó; death ưu tiên hơn retry. Nếu không thất bại:

```
R = progress + subgoal + interaction + cooperation + gem_budget
    + gray_first + exit + success + perfect
progress = 2/2 * sum_i max(0, p_i(t)-best_i(t-1))
best_i(t) = max(best_i(t-1), p_i(t))
subgoal = 1 * count(new subgoal IDs)
interaction = 0.5 * count(new interaction IDs)
cooperation = 2 * count(new cooperation IDs)
gem_budget = 2 * count(new gem IDs)/N_gems (0 if N_gems=0)
gray_first = 3 * indicator(first gray collected)
exit = 3 * count(new agents reaching their correct exit)
success = 30 * indicator(valid team completion)
perfect = 5 * indicator(valid Perfect completion)
```

Normal Good: cả hai tới exit nhưng chưa đủ gem. Normal Perfect: đủ tất cả gem (kể cả trường hợp level không có gem). Hard Perfect: ít nhất một gray; không có Good. Exit riêng lẻ không kết thúc episode. Hai agent phải đồng thời ở đúng exit theo snapshot; đây là quyết định thiết kế cần đối chiếu engine nếu game khóa agent tại exit.

## 4. Route progress and integration contract
GameState nguồn (pp.8–11) có position, alive, element, GemState.collected, ExitState.reached, mechanism states và EpisodeState. Chưa có code game, level geometry, checkpoint graph, contact history hay event detector. Do đó rewards.py là engine độc lập, không tự giả định có những trường này trong GameState.

Adapter cần xây dựng route/checkpoint graph riêng cho từng level và nguyên tố. Đỉnh là vùng đứng an toàn/checkpoint, cạnh là hành động khả thi (jump, đi bộ, platform, door...) có điều kiện về hazard, cơ cấu và phối hợp. Không dùng khoảng cách Euclidean trực tiếp đến exit. Gán checkpoint theo thứ tự tiến độ nhiệm vụ, ví dụ K đoạn: p=(k+q)/K, với k là số đoạn đạt, q là tỷ lệ tiến độ dọc đoạn đang xét trong [0,1]. Với nhánh, dùng các mốc tương đương về nhiệm vụ; không reset p khi đổi mục tiêu và không tính shortcut xuyên tường. Chỉ xác nhận checkpoint khi đạt vùng an toàn hoặc hoàn tất điều kiện. Nếu chưa có graph, dùng p=0 cho cả hai (sparse fallback) thay vì giả mạo tiến độ. Adapter phải xử lý detour để hỗ trợ partner và thiết kế route cho gray bắt buộc ở hard level. Graph/estimator chưa được cài vì không có layout.

Ánh xạ snapshot:
- tick: EpisodeState.timestep hoặc bộ đếm transition RL liên tục.
- alive: PlayerState.alive theo element (fire/water).
- exits: kiểm tra hiện tại ở đúng ExitState theo element; nếu reached là sticky phải tính lại từ game collision/contact.
- collected: tập ID GemState.collected, tích lũy kể cả khi game xóa object; engine game xác thực đúng màu.
- progress: estimator ở trên, [0,1].
- events: tuple Milestone(kind, id, actors); level spec whitelist ID->kind. Detector dùng lịch sử contact, causal link button/lever->controlled_mechanism_ids, passage/arrival checkpoint và actor attribution. Không phát event chỉ vì đổi trạng thái cơ cấu. Với hỗ trợ nhiều bước, lưu pending support và chỉ xác nhận khi beneficiary đạt outcome nhờ hỗ trợ. Box/rock phải thực sự giải quyết objective, không chỉ chạm button. Không phát event dựa trên timestamp hoặc ID mới sinh. Một cooperation event phải gồm cả fire và water.
- retry: engine-confirmed Retry; timeout/truncation không mặc định là death/retry, caller xử lý riêng.

Ví dụ API (Python >=3.10, PyYAML):
```python
from rewards import RewardEngine, LevelSpec, Snapshot, Milestone
engine = RewardEngine()
spec = LevelSpec(False, {'red1':'red'}, {'door1_pass':'cooperation'})
engine.reset(spec, Snapshot(0, {'fire':True,'water':True},
    {'fire':False,'water':False}, {'fire':0.,'water':0.}))
result = engine.step(Snapshot(1, {'fire':True,'water':True},
    {'fire':False,'water':False}, {'fire':0.,'water':.2},
    events=(Milestone('cooperation','door1_pass',('fire','water')),)))
# result.total=2.2, result.rewards={'fire':2.2,'water':2.2}
# result.components: breakdown; result.done, result.grade
```
Gọi reset mỗi episode, step đúng một lần sau transition; không cộng result.rewards của hai agent để thành team return (sẽ nhân đôi). Lịch sử best, claimed IDs, gem IDs, exit IDs là trạng thái nội bộ; nếu cần Markov observation cho learner, expose chúng hoặc dùng recurrent policy.

## 5. Anti-exploitation and limits
High-water progress giới hạn tổng progress <=2/episode, nhưng không phạt backtrack và không bảo đảm policy invariance như potential-based shaping. Gem cơ bản <=2, Gray bonus <=3, exit <=6, mỗi milestone chỉ một lần. Tổng positive shaping trước terminal <=13 + N_subgoal + 0.5*N_interaction + 2*N_cooperation (13 là upper bound lỏng; 2+2+3+6=13). Cần kiểm tra bound theo từng level; nếu số milestone lớn, giảm weights hoặc giảm milestone dư thừa để success chiếm ưu thế. Không đảm bảo death xóa reward tích lũy trước đó. Agent có thể thu shaping rồi cố tình Retry hoặc đứng im; cần rollout kiểm tra return có discount và giới hạn episode bên ngoài. Reward không xác minh vật lý hoặc causal attribution độc lập; adapter phải đáng tin. Mọi trọng số ban đầu chưa tối ưu. Không phạt idle để hỗ trợ giữ button; nguy cơ stall cần theo dõi success rate, episode length và retry rate (không dùng thời gian làm grade).

## 6. Acceptance criteria
Unit tests chạy độc lập; event ID không hợp lệ bị từ chối, duplicate tick bị từ chối, loop không sinh reward lặp, success/grade/death đúng quy tắc. Integration test trên game thật là bước tiếp theo: replay A1/S1–S5/O1–O7, đúng/sai hazard, exit sai màu, hard thiếu gray, và đo success, grade, death, component return theo seed. Không tuyên bố đã hoàn thành integration test.

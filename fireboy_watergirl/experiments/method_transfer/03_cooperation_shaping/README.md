# 03 — Cooperation shaping

**Câu hỏi:** bổ sung tín hiệu cho subgoal phối hợp có cải thiện các layout cần button, lever, door và elevator hay không?

C0 là baseline. C1 thêm first-use +0.5 cho linked control; C2 bounded high-watermark subgoal; C3 hợp nhất. P1 dùng potential-based-style progress từ state score; H1 kết hợp first-use control và generalized state potential (goal 6, setup 4, mechanism 5), không dùng level-specific high-watermark. C3/P1 là ứng viên cũ, không phải cấu hình chính thức.

- Targeted control/subgoal experiment: 7 training runs, 5M ticks, seed 0; tất cả 0% full success ở L5/L7.
- C3 repeat 2 trên L7: 95/100 stochastic episodes có verified lift milestone; 96/100 Watergirl lên upper platform; full success vẫn 0%.
- P1 repeat 4 trên L5: 4/100 stochastic success seed 0; seed 1/2 đều 0%. P1 coverage L1/L2/L3 giữ 100/97/100%; L4–L8 chưa đạt success ổn định (ngoại lệ 4% L5).
- Curriculum và điều chỉnh gamma/lambda trên L7: 0% full success trong cả bốn cases đánh giá full spawn. Không đưa curriculum vào ứng viên chung.
- **H1 repeat 2**, 5M ticks/layout, seed 0, selected-checkpoint independent evaluation 50 episodes/mode: L5 đạt **49/50 stochastic success (98%)**, 0/50 greedy; verified gate milestone 49/50. L1 0%; L8 6% stochastic, L2/L3 100%; L4/L6/L7 0%. Điều này thúc đẩy ablation để khôi phục navigation. Không kết luận thêm reward phối hợp tự nó gây mất tập nhảy, vì có thay đổi temporal settings và các thành phần reward khác.

Tệp: [metrics](metrics.csv), [result records](result_records.json) (có reward components, event counts, failure outcomes), [protocols](protocols.json), [native gates](validation.json), [curriculum milestones](curriculum_milestones.csv).

Notebook: [cooperation pilot](cooperation_pilot.ipynb), [coverage extension](coverage_extension.ipynb) (cần prior 17-run output, không standalone), [hybrid H1 pilot](hybrid_h1_pilot.ipynb) (cấu hình lịch sử, không phải Final Pilot). Hai notebook đầu giữ source và orchestration lịch sử, tiêu đề được đổi để điều hướng; các ID nội bộ phục vụ provenance. Kết quả curriculum/targeted được lưu compact, archive nguồn giữ bên ngoài Git.

**Kết luận:** đã có hành vi phối hợp trung gian, không đồng nghĩa hoàn thành toàn bộ các layout. H1 có tín hiệu hứa hẹn nhưng chưa đủ đồng nhất; sang phase 4 để giữ cả navigation và cooperation.

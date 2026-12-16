# Literature and method-transfer provenance

Sources already consulted for the diagnostic and cooperation pilots. Original study techniques are motivation, not claims of implementation equivalence. Historical experiment labels in citations identify artifact provenance only.

1. Carroll, M., Shah, R., Ho, M. K., Griffiths, T., Seshia, S., Abbeel, P., & Dragan, A. (2019). On the Utility of Learning about Humans for Human-AI Coordination. NeurIPS 32. https://papers.nips.cc/paper/2019/hash/f5b1b89d98b7286673128a5fb112cb9a-Abstract.html — research basis for self-play and human-aware coordination; this FWG pilot is not a reproduction of the paper's results.
2. Schulman, J., Wolski, F., Dhariwal, P., Radford, A., & Klimov, O. (2017). Proximal Policy Optimization Algorithms. arXiv:1707.06347. https://arxiv.org/abs/1707.06347 — clipped PPO objective.
3. Dabney, W., Ostrovski, G., & Barreto, A. (2021). Temporally-Extended ε-Greedy Exploration. ICLR. https://arxiv.org/abs/2006.01782 — temporal persistence in exploration. FWG V2 uses fixed action repeat in PPO; it does not implement this paper's epsilon-greedy algorithm.
4. An Analysis of Frame-skipping in Reinforcement Learning (2021), arXiv:2102.03718. https://arxiv.org/abs/2102.03718 — action repetition and reduced decision frequency; it does not establish repeat 4 as optimal for FWG.
5. Cobbe, K., Klimov, O., Hesse, C., Kim, T., & Schulman, J. (2019). Quantifying Generalization in Reinforcement Learning. ICML, PMLR 97. https://proceedings.mlr.press/v97/cobbe19a.html — CoinRun sparse positive reward at coin, death terminates without separate negative penalty, 1000-step cap. FWG reward shaping is a separate design.
6. Farama Foundation. Gymnasium: Handling Time Limits. https://gymnasium.farama.org/tutorials/gymnasium_basics/handling_time_limits/ — distinguishes termination and truncation for bootstrapping.
7. AyushG225. FireboyWatergirlRL. https://github.com/AyushG225/FireboyWatergirlRL and https://github.com/AyushG225/FireboyWatergirlRL/blob/main/firewater/temple_env.py — public reference implementation with relative hazard features; not a peer-reviewed paper. FWG features are independently implemented; no BC/DAgger from this repository is used.
8. funthao-ngtr/Human-AI-Coordination, commit dcf839f97217347a19d49a2a443af377f2faa492. https://github.com/funthao-ngtr/Human-AI-Coordination/tree/dcf839f97217347a19d49a2a443af377f2faa492/fireboy_watergirl — native physics, action IDs and Level 1 geometry. Files directly compared include game_engine/player.py, environment/mechanics.py, environment/actions.py, environment/observations.py and game/levels/level_01.json.
9. Ng, A. Y., Harada, D., & Russell, S. J. (1999). Policy Invariance Under Reward Transformations: Theory and Application to Reward Shaping. ICML, pp. 278–287. https://people.eecs.berkeley.edu/~pabbeel/cs287-fa09/readings/NgHaradaRussell-shaping-ICML1999.pdf — distinguishes heuristic distance/subgoal rewards from discount-consistent potential-based shaping. V2.4 uses bounded history-dependent high-watermark shaping rather than gamma*Phi(s')-Phi(s); no policy-invariance guarantee is claimed.
10. Devlin, S., & Kudenko, D. (2016). Plan-based reward shaping for multi-agent reinforcement learning. The Knowledge Engineering Review, 31(1), 44–58. https://doi.org/10.1017/S0269888915000181 — motivates subgoal/joint-task signals for sparse multi-agent rewards. V2.4 does not implement STRIPS planning or the paper's potential-generation algorithm; weights and stage definitions are original pilot choices.


## Interpretation
H1/H1N are project-specific adaptations. Discounted potential component and signed navigation heuristic are distinct; no policy-invariance or cross-layout guarantee is claimed. See the [reuse matrix](../../docs/method_transfer/overcooked_to_fwg_comparison.md).

## Ghi chú cho báo cáo — nguồn gốc các điều chỉnh khi chuyển giao

Cập nhật 16/12/2026. Đây là bảng truy vết nguồn gốc thiết kế, không phải kết luận final pilot. Các nguồn [1]–[10] tương ứng danh mục phía trên.

| Điều chỉnh | Cơ sở tham khảo | Phần triển khai/thiết kế của nhóm |
|---|---|---|
| PPO Self-play và PPO-BC | Carroll et al. (2019) [1]; Schulman et al. (2017) [2]; [implementation Overcooked của tác giả, commit được cố định](https://github.com/HumanCompatibleAI/overcooked_ai/tree/739950a079cdaed5a44fcc662efc40244c205d06) | Giữ nguyên nguyên lý shared-policy self-play, PPO objective và human-aware training với BC partner; xây dựng adapter FWG và triển khai pilot PyTorch. PPO-BC runtime và parity với RLlib cần được xác minh riêng. |
| Egocentric observation | FireboyWatergirlRL [7], cụ thể temple_env.py (absolute/egocentric và đặc trưng hazard tương đối) | Tự xây dựng feature vector phù hợp với physics, role, hazard, mục tiêu và cơ chế tương tác trong native FWG; kích thước vector và lựa chọn feature do nhóm quyết định. Không sử dụng quy trình DAgger/BC của repo tham khảo. |
| Action repeat / decision frequency | Dabney et al. (2021) [3]; nghiên cứu frame-skipping [4] | Lặp hành động cố định trong PPO, giữ physics tick của native environment; chọn repeat qua diagnostic và ablation, không sao chép thuật toán epsilon-greedy hay giả định repeat 2/4 là tối ưu theo bài báo. |
| Death penalty trực tiếp bằng 0 | CoinRun, Cobbe et al. (2019) [5] | Death vẫn kết thúc episode; có thể mất cơ hội nhận success reward và nhận shaping khác. Đây là lựa chọn thử nghiệm nhằm tránh cản trở exploration, không phải kết luận death penalty luôn có hại. |
| Navigation và subgoal shaping | Ng et al. (1999) [9] | Đặc trưng khoảng cách, potential, mục tiêu trung gian, hệ số, điều kiện phát reward do nhóm xây dựng. H1N chứa signed navigation heuristic nên không tuyên bố toàn bộ reward có bảo đảm policy invariance. |
| Cooperation và control activation | Devlin & Kudenko (2016) [10], kết hợp cơ sở subgoal shaping [9] | Thiết kế tín hiệu kích hoạt button/lever, trạng thái cơ chế và hỗ trợ đồng đội theo FWG; không triển khai STRIPS hay thuật toán sinh potential của bài báo. |
| Termination, truncation, bootstrap | Gymnasium [6] và native engine [8] | Adapter phân biệt death/success với timeout, giữ nguyên semantics của môi trường; kiểm tra GAE và accounting theo physics tick. |
| H1/H1N, các reward weights, hyperparameter và kiến trúc MLP | Tổng hợp các cơ sở trên và kết quả thực nghiệm | Cấu hình cụ thể là thiết kế thực nghiệm của nhóm, được kiểm tra bằng ablation, multi-layout pilot và seed; không phải một phương pháp nguyên bản từ paper bên ngoài. |

### Flow trình bày trong báo cáo (4 giai đoạn)
1. **Baseline:** thử chuyển giao nguyên lý PPO Self-play và các thiết lập cơ bản; vấn đề học kỹ năng vận động và phối hợp thúc đẩy các thử nghiệm tiếp theo.
2. **Hazard/navigation:** tham khảo egocentric observation, temporal exploration, frame-skipping và platformer reward; kiểm tra khả năng nhảy/vượt hazard bằng diagnostic, observation/action-repeat ablation và native evaluation.
3. **Cooperation:** tham khảo reward shaping theo subgoal và joint-task; thiết kế tín hiệu cho button, lever và các cơ chế hỗ trợ đồng đội; phân tích trade-off với kỹ năng vận động.
4. **Combined configuration:** kết hợp các thành phần có triển vọng và ablation; đánh giá cấu hình chung trên Level 1–8, không train Level 9–10 trong pilot hiện tại. Chỉ kết luận khả năng học các kỹ năng/layout có bằng chứng thực nghiệm; không tuyên bố đã giải quyết toàn bộ layout hoặc đã freeze reward khi chưa có đủ kết quả.

### Cách diễn đạt đề xuất
> Nghiên cứu kế thừa nguyên lý PPO Self-play và PPO-BC từ Carroll et al. (2019), đồng thời điều chỉnh biểu diễn trạng thái, tần suất lựa chọn hành động và hàm phần thưởng để phù hợp với cooperative platformer. Các điều chỉnh được định hướng bởi nghiên cứu về temporal exploration, frame-skipping, reward shaping và implementation tham khảo công khai. Công thức cụ thể, đặc trưng quan sát, trọng số reward và thông số huấn luyện được thiết kế và lựa chọn thông qua các thí nghiệm của nhóm trên môi trường FWG. Quá trình này là chuyển giao phương pháp, không phải sao chép nguyên trạng implementation hoặc chuyển checkpoint Overcooked.

**Điều kiện so sánh chính thức:** PPO Self-play và PPO-BC phải dùng cùng mục tiêu nhiệm vụ, các component/weights và schedule reward tương đương, cùng giao diện và quy tắc đánh giá; khác biệt trọng tâm là đối tác huấn luyện. Pilot chỉ là bằng chứng lựa chọn cấu hình, không thay thế formal training hoặc kiểm chứng PPO-BC.

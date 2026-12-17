# Trajectory firewater-hh-v2

Mỗi episode là một tệp JSON Lines nén gzip. [EpisodeRecorder và validate_episode](../../src/firewater/collection.py) quy định ba loại bản ghi.

| Bản ghi | Trường chính | Ý nghĩa |
|---|---|---|
| header | schema, episode_id, session_id, pair_id, players, level_id, split, practice, consent, fps, max_steps, state, observation | Trạng thái và hai observation ban đầu. Mục tiêu 60 tick/s, tối đa 3.600 tick. |
| transition | t, action, reward, reward_breakdown, next_state, next_observation, terminated, truncated, termination_reason, elapsed_ms | Một bước chung, t từ 0. Thứ tự action là Fire rồi Water. |
| footer | episode_id, steps, team_return, duration_seconds, success, end_reason, valid, terminated, truncated | Tổng kết episode. Lượt hủy chưa kết thúc hợp lệ được tách riêng. |

Observation trước action t lấy từ header nếu t = 0, còn lại từ next_observation của bước trước. Mỗi vai có 1.952 đặc trưng. Các nhãn 0–5 lần lượt là đứng yên, trái, phải, nhảy, trái + nhảy, phải + nhảy.

[Chuyển đổi H1N](../../training/behavior_cloning/convert_h1n_dataset.py) replay chuỗi action gốc, đối chiếu observation, reward và kết thúc. Mỗi cặp tick tạo một mốc quyết định với hai vector 664 chiều. Mask riêng mỗi vai giữ action không đổi trong cặp tick. Nếu còn một tick cuối thì giữ nhãn của tick đó. File NPZ chứa obs, actions và mask. Split giữ nguyên theo manifest.

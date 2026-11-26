# OVERCOOKED ENVIRONMENT VERIFICATION REPORT

**Project:** Reproduction of Human-AI Coordination Methods on Overcooked  
**Environment:** Overcooked-AI  
**Layout kiểm thử:** `cramped_room`  
**Mục đích:** Xác minh môi trường Overcooked và đối chiếu implementation với mô tả trong paper *On the Utility of Learning about Humans for Human-AI Coordination*.

---

## 1. Mục tiêu

Giai đoạn này nhằm xác minh rằng môi trường Overcooked được thiết lập đúng và có thể sử dụng cho các thí nghiệm Multi-Agent Reinforcement Learning (MARL).

Hai nội dung chính được thực hiện:

1. Đối chiếu cơ chế môi trường trong paper với implementation trong repository.
2. Kiểm thử quy trình tương tác của hai agent thông qua một episode trên layout `cramped_room`.

Kết quả là cơ sở để chuyển sang giai đoạn kiểm tra và chạy thử thuật toán PPO Self-play.

## 2. Đối chiếu môi trường với paper

### 2.1. Gameplay

**Paper mô tả**

Overcooked là môi trường phối hợp giữa hai người chơi/agent. Hai agent cùng hoạt động trong một nhà bếp và cần phối hợp để hoàn thành việc chuẩn bị, nấu và giao soup.

Quy trình nấu soup cơ bản:

1. Thu thập 3 củ hành (onions).
2. Đưa hành vào nồi (pot).
3. Chờ soup nấu trong 20 timesteps.
4. Lấy đĩa (plate).
5. Lấy soup đã nấu và giao cho khách hàng.

Hai agent cùng chia sẻ mục tiêu hoàn thành đơn hàng và nhận reward từ việc giao soup thành công.

**Code thực tế**

Repository triển khai các đối tượng và cơ chế tương ứng trong môi trường Overcooked, bao gồm người chơi, vật phẩm, nồi nấu, đĩa, soup, quầy giao hàng và các thao tác tương tác.

**Kết luận**

Cơ chế gameplay trong code tương ứng với quy trình phối hợp nấu và giao soup được mô tả trong paper.

### 2.2. State

**Paper mô tả**

Môi trường cần biểu diễn trạng thái hiện tại của trò chơi để agent có thể đưa ra hành động. Trạng thái phản ánh vị trí và tình trạng của người chơi, vật phẩm và các đối tượng tương tác trong nhà bếp.

**Code thực tế**

Repository biểu diễn trạng thái môi trường thông qua các cấu trúc dữ liệu của Overcooked, trong đó có:

- Vị trí và hướng di chuyển của từng người chơi.
- Vật phẩm mà người chơi đang cầm.
- Trạng thái các đối tượng trong nhà bếp.
- Trạng thái nồi nấu và quá trình chuẩn bị soup.
- Các thông tin liên quan đến đơn hàng và tiến trình episode.

Đối với PPO, repository còn cung cấp cơ chế mã hóa trạng thái thông qua `lossless_state_encoding()`. Kích thước mã hóa có dạng:

`(height, width, 26)`

Đây là biểu diễn trạng thái dạng tensor với các kênh thông tin phục vụ việc xây dựng observation cho agent.

**Kết luận**

Code có cơ chế lưu trữ trạng thái môi trường và cung cấp phương thức mã hóa trạng thái phục vụ huấn luyện PPO.

### 2.3. Observation

**Paper mô tả**

Agent cần nhận được observation từ môi trường để lựa chọn hành động. Observation là thông tin mà agent sử dụng trong quá trình ra quyết định.

**Code thực tế**

Repository cung cấp các cách biểu diễn observation khác nhau tùy theo thuật toán:

- PPO sử dụng lossless state encoding, với 26 kênh thông tin trên mỗi vị trí của bản đồ.
- Các phương thức xử lý dữ liệu và đặc trưng phục vụ Behavior Cloning sử dụng biểu diễn feature riêng.

Trong quá trình kiểm tra code, cần phân biệt observation dạng mã hóa trạng thái dùng cho PPO với feature vector dùng trong Behavior Cloning. Hai biểu diễn này không nên được xem là cùng một loại đầu vào.

**Kết luận**

Repository hỗ trợ các biểu diễn đầu vào phù hợp với từng phương pháp học. Không nên đồng nhất observation của PPO với feature vector của BC.

### 2.4. Action space

**Paper mô tả**

Mỗi agent có thể lựa chọn một trong sáu hành động:

| Action | Ý nghĩa |
|---|---|
| Up | Di chuyển lên |
| Down | Di chuyển xuống |
| Left | Di chuyển sang trái |
| Right | Di chuyển sang phải |
| No-op | Không thực hiện hành động |
| Interact | Tương tác với đối tượng |

**Code thực tế**

Action space của môi trường được xác nhận có 6 hành động.

Các hành động được xử lý thông qua cơ chế tương tác của môi trường, bao gồm di chuyển và tương tác với những đối tượng như hành, nồi, đĩa và quầy giao hàng.

**Kết luận**

Action space trong code phù hợp với sáu hành động được mô tả trong paper.

### 2.5. Reward

**Paper mô tả**

Hai agent cùng nhận reward khi phối hợp hoàn thành nhiệm vụ giao soup. Reward chính được ghi nhận khi giao soup thành công.

Theo mô tả gameplay, một lần giao soup thành công mang lại 20 điểm reward.

**Code thực tế**

Cấu hình PPO trong repository có reward chính và các thành phần reward shaping.

Các giá trị shaping mặc định được ghi nhận trong cấu hình đã kiểm tra:

| Thành phần | Giá trị |
|---|---:|
| Put object into pot | 3 |
| Pick up dish | 3 |
| Pick up soup | 5 |
| Distance-based shaping | 0 |

Reward chính được môi trường trả về sau mỗi bước tương tác.

Cần lưu ý rằng reward shaping là thành phần hỗ trợ quá trình học, không đồng nghĩa với reward chính của nhiệm vụ. Các giá trị shaping cũng cần được đối chiếu theo đúng cấu hình thực nghiệm được sử dụng.

**Kết luận**

Code triển khai reward chính và reward shaping phục vụ huấn luyện PPO. Khi tái lập thí nghiệm cần ghi nhận riêng hai loại reward và kiểm tra cấu hình được sử dụng.

### 2.6. Agent interaction

**Paper mô tả**

Hai agent hoạt động trong cùng một môi trường, cùng tham gia hoàn thành nhiệm vụ và có thể ảnh hưởng đến hành động của nhau.

Ví dụ:

- Hai agent có thể di chuyển vào cùng khu vực và cản trở nhau.
- Một agent có thể nhường đường để agent còn lại thực hiện nhiệm vụ.
- Hai agent cần phân chia và phối hợp các công việc như lấy hành, nấu soup, lấy đĩa và giao soup.

Khả năng phối hợp là yếu tố quan trọng trong bài toán Human-AI Coordination.

**Code thực tế**

Repository triển khai hai người chơi trong cùng một trạng thái môi trường. Các hành động của cả hai người chơi được xử lý trong quá trình cập nhật trạng thái.

Vì vậy, hành động của một người chơi có thể ảnh hưởng đến vị trí, khả năng di chuyển và các tương tác mà người chơi còn lại có thể thực hiện.

**Kết luận**

Code hỗ trợ cơ chế tương tác giữa hai agent trong cùng môi trường, phù hợp với cấu trúc bài toán phối hợp được mô tả trong paper.

### 2.7. Bảng tổng hợp đối chiếu

| Thành phần | Paper mô tả | Code thực tế | Kết luận |
|---|---|---|---|
| Gameplay | Hai agent phối hợp nấu và giao soup | Có cơ chế nấu, tương tác và giao soup | Phù hợp |
| State | Trạng thái người chơi và đối tượng trong bếp | Có cấu trúc state và lossless encoding | Phù hợp |
| Observation | Agent nhận thông tin để ra quyết định | PPO dùng lossless encoding; BC dùng feature riêng | Có nhiều biểu diễn theo thuật toán |
| Action space | 6 hành động | Action space có 6 hành động | Phù hợp |
| Reward | Reward chính từ giao soup thành công | Có reward chính và reward shaping | Phù hợp về cơ chế; cần cố định cấu hình khi chạy |
| Agent interaction | Hai agent cùng phối hợp trong môi trường | Hai agent cùng tác động lên trạng thái chung | Phù hợp |

**Nhận xét chung:** Qua quá trình kiểm tra, các thành phần cơ bản của môi trường trong repository phù hợp với mô tả gameplay và cấu trúc bài toán trong paper. Tuy nhiên, việc đối chiếu này chỉ xác minh môi trường và các cơ chế liên quan; chưa chứng minh rằng toàn bộ thuật toán huấn luyện và kết quả thực nghiệm đã được tái lập thành công.

---

## 3. Kiểm thử quy trình tương tác của môi trường

### 3.1. Mục tiêu kiểm thử

Kiểm tra khả năng khởi tạo môi trường, thực hiện hành động, cập nhật trạng thái và kết thúc episode trên layout `cramped_room`.

### 3.2. Cấu hình kiểm thử

| Thuộc tính | Giá trị |
|---|---|
| Environment | Overcooked-AI |
| Layout | `cramped_room` |
| Số lượng agent | 2 |
| Action space | 6 |
| Episode horizon | 400 timesteps |

### 3.3. Kết quả kiểm thử

**Test 1 – Environment initialization**

Môi trường được khởi tạo thành công với layout `cramped_room`.

Kết quả ghi nhận:

- Khởi tạo environment thành công.
- Có hai người chơi.
- Action space có 6 hành động.
- Timestep ban đầu bằng 0.

<Đánh giá: PASS>

**Test 2 – Reset**

Phương thức `reset()` được sử dụng để khởi tạo episode.

Trong implementation được kiểm tra, trạng thái ban đầu được thiết lập trong `env.state`. Không nên mặc định rằng `reset()` trả về state trực tiếp như một số API Gymnasium mới.

<Đánh giá: PASS>

**Test 3 – Step và action**

Phương thức `step()` được sử dụng để đưa hành động vào môi trường và thực hiện một bước tương tác.

Implementation trả về:

`(next_state, sparse_reward, done, info)`

Trong đó:

- `next_state`: trạng thái sau khi thực hiện hành động.
- `sparse_reward`: reward nhận được tại bước hiện tại.
- `done`: trạng thái kết thúc episode.
- `info`: thông tin bổ sung.

Môi trường đã thực hiện được các bước tương tác thông qua action space gồm sáu hành động.

<Đánh giá: PASS>

**Test 4 – Reward**

Môi trường trả về reward sau khi thực hiện bước tương tác.

Trong episode kiểm thử ngẫu nhiên đã chạy, tổng reward ghi nhận bằng 0. Điều này không chứng minh reward mechanism bị lỗi, vì chuỗi hành động ngẫu nhiên có thể không hoàn thành được nhiệm vụ giao soup.

Việc xác minh đầy đủ reward dương cần một test riêng với chuỗi hành động thực hiện thành công việc nấu và giao soup.

<Đánh giá: PASS đối với việc trả về reward; chưa xác minh reward dương trong episode này>

**Test 5 – State transition**

Sau khi thực hiện hành động, môi trường cập nhật trạng thái và trả về `next_state`.

Kết quả kiểm thử xác nhận quá trình tương tác có thể thực hiện và trạng thái môi trường được cập nhật.

<Đánh giá: PASS>

**Test 6 – Episode termination**

Episode kiểm thử được chạy đến giới hạn 400 timesteps trên layout `cramped_room`.

Kết quả xác nhận môi trường có thể thực thi một episode với horizon đã thiết lập.

<Đánh giá: PASS>

### 3.4. Bảng tổng hợp kiểm thử

| Test case | Kết quả | Ghi chú |
|---|---|---|
| Environment initialization | PASS | Khởi tạo thành công |
| Reset | PASS | State ban đầu được thiết lập |
| Action space | PASS | Có 6 hành động |
| Step | PASS | Thực hiện được bước tương tác |
| Reward output | PASS | Reward được trả về; tổng reward episode ngẫu nhiên bằng 0 |
| State transition | PASS | Trạng thái được cập nhật |
| Termination | PASS | Episode chạy đến 400 timesteps |

---

## 4. Kết luận

Qua quá trình đối chiếu paper và kiểm thử môi trường, có thể đưa ra các kết luận:

1. Repository Overcooked-AI cung cấp các cơ chế gameplay cơ bản phù hợp với bài toán phối hợp hai agent được mô tả trong paper.
2. Môi trường có cấu trúc state, observation và action space phục vụ quá trình tương tác và huấn luyện.
3. Hai agent có thể cùng hoạt động trong một môi trường và tác động đến trạng thái chung.
4. Môi trường `cramped_room` đã được khởi tạo và kiểm thử thành công.
5. Episode kiểm thử đã chạy đến 400 timesteps, xác nhận quy trình tương tác cơ bản hoạt động.

**Kết luận cuối cùng:** Môi trường Overcooked đã vượt qua các kiểm tra cơ bản về thiết lập và tương tác, đủ điều kiện để chuyển sang giai đoạn kiểm tra quy trình huấn luyện PPO Self-play.

Tuy nhiên, kết quả này chưa đồng nghĩa với việc đã tái lập thành công toàn bộ thí nghiệm trong paper. Các bước tiếp theo vẫn cần xác minh quá trình PPO khởi tạo, huấn luyện, ghi nhận reward, lưu checkpoint và đo runtime.

---

## 5. Phạm vi và giới hạn của report

Report này ghi nhận kết quả kiểm tra môi trường, không phải báo cáo kết quả huấn luyện thuật toán.

Các nội dung chưa được xác nhận trong phạm vi kiểm thử này:

- Chưa xác minh một episode có reward dương bằng chuỗi hành động hoàn thành nhiệm vụ.
- Chưa đánh giá chất lượng phối hợp của hai agent.
- Chưa xác minh hiệu năng PPO sau huấn luyện.
- Chưa xác nhận kết quả thực nghiệm có thể tái lập như paper.

Các nội dung trên sẽ được kiểm tra ở những giai đoạn tiếp theo của dự án.

**Trạng thái công việc: DONE – Environment setup verification and interaction testing.**
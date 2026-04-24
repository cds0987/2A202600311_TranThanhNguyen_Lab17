# Lab #17 – Multi-Memory Agent với LangGraph

## 🎯 Mục tiêu
Xây dựng **Multi-Memory Agent** sử dụng LangGraph, có khả năng:
- Ghi nhớ sở thích người dùng (user preferences)
- Truy xuất thông tin từ nhiều loại memory
- Cải thiện chất lượng phản hồi qua nhiều session

---

## 📦 Deliverables
- Agent hoàn chỉnh với **full memory stack**
- **Benchmark report**:
  - So sánh agent **có memory vs không memory**
  - Thực hiện trên **10 multi-turn conversations**
  - Bao gồm:
    - Response relevance
    - Context utilization
    - Token efficiency
    - Memory hit rate
    - Token budget breakdown

- **GitHub repository** chứa:
  - Source code
  - Benchmark results
  - Phân tích metrics

---

## ⏱ Thời gian
- 2 giờ

---

## 🧠 Memory System Requirements

### 1. Implement 4 Memory Backends
- **Short-term memory**
  - `ConversationBufferMemory`

- **Long-term memory**
  - `Redis`

- **Episodic memory**
  - JSON log (lưu các sự kiện/episodes)

- **Semantic memory**
  - `Chroma` (vector database)

---

### 2. Build Memory Router
Thiết kế cơ chế chọn memory phù hợp dựa trên **intent**:

- User preference → Long-term memory  
- Factual recall → Semantic memory  
- Experience recall → Episodic memory  

---

### 3. Context Window Management
- Auto-trim khi gần vượt context limit
- Eviction theo **priority-based hierarchy (4 levels)**

---

### 4. Benchmark System
So sánh agent:
- Có memory
- Không memory

Trên các tiêu chí:
- Response relevance
- Context utilization
- Token efficiency

---

## 🔄 Multi-Session Behavior (Expected)

### Session 1
- User: “tôi thích Python, không thích Java”
- Agent:
  - Ghi vào Redis (long-term memory)

### Session 2
- Agent load memory
- Chủ động gợi ý Python solution (không cần hỏi lại)

### Session 3
- Recall episode:
  - User từng “confused async/await”
- Agent:
  - Tự động bổ sung giải thích chi tiết hơn

---

## 📊 Evaluation Metrics

- Response relevance
- User satisfaction
- Memory hit rate
- Context efficiency
- Token usage breakdown

---

## 🔑 Key Takeaways

1. Không có “one-size-fits-all”  
   → Cần ít nhất:
   - Short-term + Long-term  
   - Có thể thêm episodic/semantic tùy use case  

2. Memory retrieval quality quyết định agent quality  
   → Retrieval kém = context sai = câu trả lời sai  

3. Memory write-back cần thiết kế cẩn thận  
   - Ghi gì?
   - Khi nào ghi?
   - Xử lý conflict?
   - TTL bao lâu?

4. Privacy phải được thiết kế từ đầu  
   → Privacy-by-Design (GDPR compliance)

---
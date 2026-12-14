# Persis Enterprise AI Assistant

پلتفرم دستیار هوشمند سازمانی On-Prem برای ERP پرسیس؛ با معماری ماژولار، اجرای کنترل‌شده ابزارها، دانش سازمانی، حافظه مکالمه و تحلیل داده مبتنی بر Semantic Engine.

## مرجع محصول و معماری

- **سند نیازمندی مدیر محصول:** `Enterprise AI Platform — Product Feature List & Technical Scope of Work v1.0` (فایل مرجع ارائه‌شده در پروژه).
- [ماتریس انطباق ۲۱ حوزه محصول، MVP و RACI](docs/architecture/product-alignment-matrix.md)
- [بازنگری معماری، Scope، Roadmap و RACI](docs/architecture/revised-architecture-and-scope.md)
- [راهنمای مستندات معماری](docs/architecture/README.md)
- [قراردادهای Data Foundation](docs/architecture/data-foundation.md)
- [قراردادهای Semantic Engine و Analytics Provider](docs/architecture/analytics-contracts.md)
- [نقشه مهاجرت و Roadmap اجرایی](docs/architecture/migration-map.md)

## مرزهای مهم Scope

- تیم توسعه AI مسئول Core، Orchestration، RAG، History/Memory، Tool/Provider adapters و Semantic/Analytics pipeline سمت AI است.
- طبق RACI سند محصول، مسئولیت اصلی طراحی و پیاده‌سازی Data Warehouse و ETL/ELT با مشاور است؛ تیم توسعه AI این بخش را پیاده‌سازی نمی‌کند.
- تیکت‌های تأییدشده می‌توانند منبع RAG در MVP باشند؛ گردش‌کار کامل Ticketing در MVP نیست.
- استقرار Local/On-Prem و یکپارچگی واقعی مجوزهای پرسیس معیار تحویل MVP هستند؛ سخت‌سازی و آمادگی Production در Stage 8 تکمیل می‌شود.
- وضعیت «در معماری» یا «در کد» به معنی Production-ready بودن نیست؛ فقط تست اجراشده و گزارش‌شده، تأیید اجرایی محسوب می‌شود.

## وضعیت جاری

- SQL Server State Foundation: چهار Repository و Integration Test واقعی SQL Server با موفقیت اجرا شده‌اند.
- Elasticsearch Conversation History: Adapter اولیه، mappingهای مستقل Conversation/Message و تست واحد/Integration opt-in اضافه شده‌اند؛ تست واقعی Elasticsearch هنوز باید در محیط توسعه اجرا شود.
- Elasticsearch User Memory: مرحله بعد پس از تثبیت History.
- Company Knowledge/RAG: Stage مستقل بعدی؛ Index و Lifecycle آن با History و Memory مشترک نخواهد بود.

---

## Setup Environment


```bash

py -3.12 -m venv .venv
python -m venv .venv
.venv\Scripts\activate

python -m pip list
python -m pip install -r .\requirements.txt -U
python -m pip list

deactivate
```




<!-- 

ollama serve
ollama list
ollama pull gemma3:1b
ollama pull qwen3-embedding:0.6b




python -m test.test_real_multi_conversation 
python -m test.test_context 
python -m test.test_real_long_memory_conversation
python -m test.test_fact_extractor
python -m test.test_real_full_conversation
python -m test.test_long_memory_multi_user
python -m test.test_embedding
python -m test.test_embedding_multiple
python -m test.test_embedding_similarity
python -m test.test_rag
python -m test.test_rag_retrieval
python -m test.test_context_with_rag
python -m test.test_real_full_conversation_with_rag
python -m test.test_real_generator_with_mcp
python -m test.test_real_full_conversation_with_mcp
python -m test.test_real_mcp_server
python -m test.test_tool_selection_benchmark
python -m test.test_real_generator_with_mcp
python -m test.test_real_generator_with_mcp
python -m test.test_real_conversation_with_mcp
python -m test.smoke_mem0_pilot
python -m pytest test/test_mem0_isolation.py -v -s
python -u -m pytest test/test_mem0_isolation.py -vv -s --override-ini="python_functions=test_*"


python -m streamlit run ui/streamlit_app.py   
-->




## پاک‌سازی حافظه‌های تستی، بدون حذف Vector Store#
Set-Location "D:\__Personal\Projects\AIAssistant"

# حذف تاریخچه گفتگوها و پیام‌های ذخیره‌شده
Remove-Item ".\data\chat_memory.json" `
    -Force -ErrorAction SilentlyContinue

# حذف واقعیت‌ها و حافظه بلندمدت کاربران آزمایشی
Remove-Item ".\data\long_memory.json" `
    -Force -ErrorAction SilentlyContinue

# اطمینان از باقی ماندن Vector Store
if (Test-Path ".\data\chroma_db") {
    Write-Host "Chroma Vector Store preserved."
} else {
    Write-Warning "Chroma Vector Store not found!"
}

Write-Host "Chat and long-memory cleanup completed."
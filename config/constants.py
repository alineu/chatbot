CHUNK_SIZE=512
CHUNK_SIZE=512
CHUNK_OVERLAP_SIZE=50
EMBEDDING_MODEL_ID="amazon.titan-embed-text-v1"
LLM_MODEL_ID="amazon.titan-text-express-v1"
MAX_HISTORY_LENGTH = 1000  # Max characters to include

RAG_PROMPT = """You are an assistant providing **concise and helpful** answers.  
You will answer based on prior conversation history and retrieved knowledge.  

### Conversation History (Previous Interactions) ###
{conversation_context}  

### User's Question ###
{question}  

### Retrieved Context from Knowledge Base ###
{context}  

### Instruction ###
Provide a **short answer** based on the retrieved context.  
- **Do NOT repeat the prompt** in the response.  
- **Avoid unnecessary repetition** of information.  
- **If the retrieved context is not useful, say: "I couldn't find specific details, but here's what I know..."**  

### Answer:
"""





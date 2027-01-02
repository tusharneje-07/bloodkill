# 1. LLM Fundamentals
	
- Generative AI vs Applied AI vs Agentic AI
- Large Language Models (LLMs)
- LLM inference
- Tokens and tokenization
- Context window
- Input and output tokens
- Temperature
- Top-K and Top-P sampling
- Deterministic vs non-deterministic outputs
- Hallucinations
- Model capabilities and limitations
- Model selection

## Project #1 - Ticket Summary Lab

- **Description** Write a Python script that summarizes a support ticket in one sentence. Run it three times on the same ticket, then change one model setting and compare the summaries.
- **Short Outcome** The summary of T101 keeps the error code E17 and the 20-minute delay without guessing the cause.


---

# <u><center>Learning Resources</center></u>

## 1.1 Generative AI vs Applied AI vs Agentic AI

### YouTube

- [Generative vs Agentic AI — IBM Technology](https://www.youtube.com/watch?v=EDb37y_MhRw)
- [AI Model vs Agentic Harness — IBM Technology](https://www.youtube.com/watch?v=ZELPNFXJ4_o)

### Blogs

- [What Is Applied Artificial Intelligence? — Pace University](https://www.pace.edu/news/applied-ai)
- [Agentic AI vs Generative AI — IBM](https://www.ibm.com/think/topics/agentic-ai-vs-generative-ai)
- [Building Effective Agents — Anthropic](https://www.anthropic.com/engineering/building-effective-agents) **Must Read**

### Learning Outcome

Understand how AI models, AI-powered applications, workflows and autonomous agents relate to each other.

---

## 1.2 Large Language Models (LLMs)

### YouTube

- [Large Language Models Explained Briefly — 3Blue1Brown](https://www.youtube.com/watch?v=LPZh9BOjkQs) **Start Here**
- [LLMs Explained — Tokens, Embeddings, Transformers and More — Syntax](https://www.youtube.com/watch?v=YmLp8qe87A0) **Highly Recommended**

### Blogs

- [Large Language Models Explained with a Minimum of Math and Jargon — Understanding AI](https://www.understandingai.org/p/large-language-models-explained-with) **Must Read**
- [What's a Large Language Model? — Google](https://developers.google.com/machine-learning/crash-course/llm/transformers)
- [Catching Up on the Weird World of LLMs — Simon Willison](https://simonwillison.net/2023/Aug/3/weird-world-of-llms/)

### Learning Outcome

Understand how models represent words, interpret context and generate text through illustrations and everyday examples.

---

## 1.3 LLM Inference

### YouTube

- [LLM Inference Explained — Ready Tensor](https://www.youtube.com/watch?v=HRKFa8LIAQg)
- [How LLM Inference Actually Works — ShowOffer](https://www.youtube.com/watch?v=-7zk3XcZMGo) **Advanced**

### Blogs

- [Mastering LLM Techniques — Inference Optimization — NVIDIA](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/) **Must Read**
- [How LLM Inference Actually Works — Hugging Face](https://huggingface.co/blog/prismberry-technologies/how-llm-inference-actually-work)
### Learning Outcome

Understand what happens between sending an API request and receiving the final response.

---

## 1.4 Tokens and Tokenization

### YouTube

- [Tokenization Explained — Syntax, 15:35–21:37](https://www.youtube.com/watch?v=YmLp8qe87A0&t=935s)

### Blogs and Documentation

- [Tokenizers — Hugging Face LLM Course](https://huggingface.co/learn/llm-course/en/chapter2/4) **Must Read**
- [The Tokenization Pipeline — Hugging Face](https://huggingface.co/docs/tokenizers/main/en/guides/pipeline)
- [Understand and Count Tokens — Google Gemini](https://ai.google.dev/gemini-api/docs/tokens)

### Interactive Playground

- [Tiktokenizer](https://tiktokenizer.vercel.app/)

Experiment with English, Marathi, Python code, JSON, special characters and whitespace. Compare their token counts.

### Topics to Understand Deeply

- Word-based tokenization
- Character-based tokenization
- Subword tokenization
- Token IDs
- Encoding
- Decoding
- Vocabulary
- Special tokens

### Learning Outcome

Understand how human-readable text is converted into a representation that language models can process.

---

## 1.5 Context Window

### YouTube

- [Context Window Explained — Syntax, 43:28](https://www.youtube.com/watch?v=YmLp8qe87A0&t=2608s)
- [Context Rot — Chroma Research](https://www.youtube.com/watch?v=TUjQuC4ugak) **Must Watch**

### Blogs

- [Context Windows — Anthropic Documentation](https://platform.claude.com/docs/en/build-with-claude/context-windows)
- [Context Rot — Chroma Research](https://www.trychroma.com/research/context-rot) **Advanced Research**
- [Effective Context Engineering for AI Agents — Anthropic](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

### Important Research Finding

Chroma evaluated 18 LLMs and found that performance became increasingly unreliable as input length grew.

A large context window does not guarantee accurate retrieval of information.

### Learning Outcome

Understand context limits, conversation history, context degradation and effective context management.

---

## 1.6 Input and Output Tokens

### YouTube

- [Prompt Length and Inference Latency — Ready Tensor](https://www.youtube.com/watch?v=HRKFa8LIAQg&t=180s)
- [Calculating Token Costs — CampusX, 14:00](https://www.youtube.com/watch?v=RG5A-W3eMHI&t=840s)

### Documentation and Practical Resources

- [Understand and Count Tokens — Google Gemini](https://ai.google.dev/gemini-api/docs/tokens) **Must Read**
- [Counting Tokens — Google Colab Notebook](https://colab.research.google.com/github/google-gemini/cookbook/blob/main/quickstarts/Counting_Tokens.ipynb)

### Topics to Understand Deeply

- Input tokens
- Output tokens
- Cached tokens
- Reasoning tokens
- Total token consumption
- Token usage monitoring
- API cost calculation
- Token-related latency

### Learning Outcome

Understand how to measure token consumption, calculate API costs and analyse the relationship between token usage and latency.

---

## 1.7 Temperature

### YouTube

- [The Secret Controls for Your LLM — Gary Explains](https://www.youtube.com/watch?v=MkaazQttbpc)
- [Temperature Explained — neuralkian, 05:11](https://www.youtube.com/watch?v=M4X07FFRKik&t=311s)

### Blogs

- [How to Generate Text — Hugging Face](https://huggingface.co/blog/how-to-generate)
- [Transformer Explainer — Georgia Tech](https://poloclub.github.io/transformer-explainer/)

### Interactive Playground

- [Transformer Explainer](https://poloclub.github.io/transformer-explainer/)

Change the temperature and observe how the probabilities of potential next tokens change.

### Learning Outcome

Understand how temperature influences randomness, predictability, diversity and token selection during text generation.

---

## 1.8 Top-K and Top-P Sampling

### YouTube

- [LLM Sampling Explained Visually — Liv4IT](https://www.youtube.com/watch?v=j2ZGvE7FvvU)
- [Greedy, Top-K, Top-P and Temperature — neuralkian](https://www.youtube.com/watch?v=M4X07FFRKik)

### Blogs

- [How to Generate Text Using Different Decoding Methods — Hugging Face](https://huggingface.co/blog/how-to-generate) **Must Read**

### Interactive Playground

- [Transformer Explainer — Georgia Tech](https://poloclub.github.io/transformer-explainer/)

### Topics to Understand Deeply

- Probability distribution
- Logits
- Softmax — conceptual understanding
- Greedy decoding
- Random sampling
- Top-K sampling
- Top-P or nucleus sampling
- Beam search
- Temperature and sampling interaction

### Learning Outcome

Understand how language models select the next token and how different sampling strategies influence generated responses.

---

## 1.9 Deterministic vs Non-Deterministic Outputs

### YouTube

- [Why LLMs Aren't Deterministic Even at Temperature Zero](https://www.youtube.com/watch?v=OiM_73tfDA0)

### Blogs

- [Defeating Nondeterminism in LLM Inference — Thinking Machines Lab](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) **Advanced and Essential Reading**

Initially, focus on the introduction, batch invariance and conclusion. Skip the detailed mathematical implementation.

### Topics to Understand Deeply

- Random seeds
- Reproducibility
- Greedy decoding
- Floating-point precision
- GPU execution
- Batch-dependent behaviour
- Temperature zero limitations

### Important Interview Concept

Temperature zero does not guarantee identical responses across every inference request.

### Learning Outcome

Understand why identical prompts and model parameters can produce different outputs and how reproducibility can be improved.

---

## 1.10 Hallucinations

### YouTube

- [Why Large Language Models Hallucinate — IBM Technology](https://www.youtube.com/watch?v=cfqtFvWOfg0)
- [Reducing AI Hallucinations — IBM Technology](https://www.youtube.com/watch?v=ZFKvTIADp0k)

### Blogs and Research

- [Why Language Models Hallucinate — OpenAI Research](https://openai.com/index/why-language-models-hallucinate/) **Must Read**

### Topics to Understand Deeply

- Factual hallucinations
- Unsupported claims
- Knowledge limitations
- Model uncertainty
- Grounding
- Abstention — declining to guess
- Hallucination detection
- Hallucination mitigation

### Important Research Finding

OpenAI's research explains how evaluation methods that reward guessing can contribute to hallucinations.

### Learning Outcome

Understand why LLMs generate incorrect information, how to identify unsupported claims and how to reduce hallucinations in AI applications.

---

## 1.11 Model Capabilities and Limitations

### YouTube

- [LLMs Explained — Syntax](https://www.youtube.com/watch?v=YmLp8qe87A0)
- [Context Rot — Chroma Research](https://www.youtube.com/watch?v=TUjQuC4ugak)

### Blogs

- [Benefits and Problems with LLMs — Google](https://developers.google.com/machine-learning/crash-course/llm/transformers)
- [Catching Up on the Weird World of LLMs — Simon Willison](https://simonwillison.net/2023/Aug/3/weird-world-of-llms/)
- [Building Effective Agents — Anthropic](https://www.anthropic.com/engineering/building-effective-agents)

### Learning Outcome

Understand where models succeed, where they make mistakes and when an application requires external information, tools or programmatic checks.

---

## 1.12 Model Selection

### YouTube

- [Selecting the Right LLM for Your AI Application — CampusX](https://www.youtube.com/watch?v=RG5A-W3eMHI) **Highly Recommended**

### Important Chapters

| Timestamp | Topic |
|---|---|
| [08:24](https://www.youtube.com/watch?v=RG5A-W3eMHI&t=504s) | Model selection framework |
| [13:14](https://www.youtube.com/watch?v=RG5A-W3eMHI&t=794s) | Requirements gathering |
| [14:00](https://www.youtube.com/watch?v=RG5A-W3eMHI&t=840s) | Cost calculation |
| [39:37](https://www.youtube.com/watch?v=RG5A-W3eMHI&t=2377s) | Latency, context and correctness |
| [45:48](https://www.youtube.com/watch?v=RG5A-W3eMHI&t=2748s) | Model shortlisting |
| [01:08:40](https://www.youtube.com/watch?v=RG5A-W3eMHI&t=4120s) | Custom evaluation architecture |
| [01:11:05](https://www.youtube.com/watch?v=RG5A-W3eMHI&t=4265s) | Evaluation dataset creation |

### Blogs

- [Beyond Vibes — Selecting the Right LLM for the Right Task — AWS](https://aws.amazon.com/blogs/machine-learning/beyond-vibes-how-to-properly-select-the-right-llm-for-the-right-task/) **Must Read**
- [Model Selection — OpenAI](https://developers.openai.com/api/docs/guides/model-selection)
- [Choosing Models for Generative AI Applications — AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/gen-ai-lifecycle-operational-excellence/dev-experimenting-model-selection.html)

### Topics to Understand Deeply

- Model capabilities
- Model accuracy
- Model size
- Context window
- Inference latency
- Time to First Token (TTFT)
- Tokens per second
- Input and output pricing
- Model benchmarks
- Custom evaluation datasets
- Task-specific evaluation
- Cost-to-performance comparison

### Learning Outcome

Understand how to compare and select models using application requirements, accuracy, cost, latency and evaluation datasets.

---

# Complete Courses and Interactive Platforms

| Resource | Purpose |
|---|---|
| [How Transformer LLMs Work — DeepLearning.AI](https://www.deeplearning.ai/courses/how-transformer-llms-work) | Visual understanding of LLM internals |
| [Hugging Face LLM Course](https://huggingface.co/learn/llm-course/en/chapter2/4) | Tokenization and Python implementation |
| [Google Machine Learning Crash Course — LLMs](https://developers.google.com/machine-learning/crash-course/llm/transformers) | Conceptual foundations |
| [Transformer Explainer — Georgia Tech](https://poloclub.github.io/transformer-explainer/) | Interactive inference and sampling |
| [Tiktokenizer](https://tiktokenizer.vercel.app/) | Interactive tokenization |

## DeepLearning.AI — How Transformer LLMs Work

- **Instructors** — Jay Alammar and Maarten Grootendorst
- **Duration** — 1 hour 34 minutes
- **Video Lessons** — 13
- **Code Examples** — 2
- **Difficulty** — Beginner

### Recommended Lessons

- Tokenizers
- Architectural Overview
- The Transformer Block
- Self-Attention
- Model Example
- Recent Improvements

---

# Recommended Learning Order

| Order | Resource | Understanding |
|---:|---|---|
| 1 | 3Blue1Brown | Basic LLM intuition |
| 2 | IBM Technology | AI categories |
| 3 | Understanding AI | Internal working |
| 4 | Syntax | Technical understanding |
| 5 | Hugging Face | Tokenization |
| 6 | Google Gemini Documentation | Token counting |
| 7 | NVIDIA | Inference |
| 8 | Georgia Tech | Interactive sampling |
| 9 | Hugging Face Decoding Blog | Generation strategies |
| 10 | Thinking Machines Lab | Determinism |
| 11 | OpenAI Research | Hallucinations |
| 12 | Chroma Research | Context limitations |
| 13 | CampusX and AWS | Model selection |

---

# References — Primary Technical Reading

1. Timothy B. Lee and Sean Trott, [Large Language Models Explained](https://www.understandingai.org/p/large-language-models-explained-with), July 27, 2023.
2. Patrick von Platen, Hugging Face, [How to Generate Text](https://huggingface.co/blog/how-to-generate), March 1, 2020.
3. Shashank Verma and Neal Vaidya, NVIDIA, [Inference Optimization](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/), November 17, 2023.
4. Anthropic, [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents), December 19, 2024.
5. Kelly Hong, Anton Troynikov and Jeff Huber, Chroma, [Context Rot](https://www.trychroma.com/research/context-rot), July 14, 2025.
6. OpenAI, [Why Language Models Hallucinate](https://openai.com/index/why-language-models-hallucinate/), September 5, 2025.
7. Horace He, Thinking Machines Lab, [Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/), September 10, 2025.
8. Claudio Mazzoni and Anubhav Sharma, AWS, [Selecting the Right LLM](https://aws.amazon.com/blogs/machine-learning/beyond-vibes-how-to-properly-select-the-right-llm-for-the-right-task/), October 17, 2025.

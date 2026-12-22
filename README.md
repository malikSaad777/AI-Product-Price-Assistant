# AI-Product-Price-Assistant

A small Python project demonstrating LLM tool/function calling across multiple model providers. The model can decide to call one Python function, `get_product_price` / `get_product_currency`, which looks up a product in a local JSON file and returns its price.

The same Python tool and tool-use loop can be used with local models or supported cloud providers. The project uses [LiteLLM](https://docs.litellm.ai/) to provide one consistent interface across providers.

Prices in `products.json` are sample data for this demo, not live market prices.

## Supported model providers

| Provider | `AI_MODEL` format | API key needed? |
|---|---|---|
| Ollama (local) | `ollama_chat/<model-name>` | No, for local models |
| llama.cpp (local GGUF) | `llamacpp/<server-model-alias>` | No by default; configurable if server auth is enabled |
| OpenAI | `openai/<model-id>` | `OPENAI_API_KEY` |
| Anthropic Claude | `anthropic/<model-id>` | `ANTHROPIC_API_KEY` |
| Google Gemini | `gemini/<model-id>` | `GEMINI_API_KEY` |
| OpenRouter | `openrouter/<provider>/<model-id>` | `OPENROUTER_API_KEY` |

LiteLLM supports many additional providers and local inference servers. See its [provider directory](https://docs.litellm.ai/docs/providers) for the exact model prefix and configuration. Model IDs change over time; use a currently available model ID from the provider you choose.

Important: Tool/function calling is a model capability, not a guarantee for every model. Choose a model that supports tool calling. Some providers or models may implement tool calling differently or have schema limitations.

## Project structure

```text
ai-product-price-assistant/
├── main.py
├── products.json
├── requirements.txt
├── .env.example
├── .gitignore
├── tests/
│   └── test_lookup.py
└── README.md
```

## Requirements

- Python 3.10+
- For local use: [Ollama](https://ollama.com/download) or a running [llama.cpp server](https://github.com/ggml-org/llama.cpp), plus a tool-capable model.
- For cloud use: an API key for the provider you select.

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/YOUR_USERNAME/AI-Product-Price-Assistant.git
   cd AI-Product-Price-Assistant
   ```

2. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create your environment file:

   **Windows PowerShell**
   ```powershell
   Copy-Item .env.example .env
   ```

   **macOS/Linux**
   ```bash
   cp .env.example .env
   ```

5. Edit `.env` and choose your provider/model. Keep API keys private; `.env` is excluded by `.gitignore`.

## Option A: Run a local model with Ollama

1. Install and start Ollama: https://ollama.com/download
2. Pull a model that supports tool calling. For example:

   ```bash
   ollama pull qwen3:4b
   ```

3. Make sure the Ollama server is running. The default local address is `http://localhost:11434`.
4. Set these values in `.env`:

   ```env
   AI_MODEL=ollama_chat/qwen3:4b
   OLLAMA_API_BASE=http://localhost:11434
   ```

5. Run the project:

   ```bash
   python main.py
   ```

Local inference does not require an OpenAI, Anthropic, or Gemini API key. Model size and speed depend on your available RAM/VRAM and quantization. If a model does not reliably call tools, try another tool-capable model.

## Option B: Run a local GGUF model with llama.cpp

This option is separate from Ollama. `llama.cpp` can load a `.gguf` model file directly and expose an OpenAI-compatible HTTP API. The project connects to that API through LiteLLM, so the product lookup tool and tool-use loop stay the same.

1. Install/build llama.cpp using its official instructions: https://github.com/ggml-org/llama.cpp
2. Start its server with a GGUF instruct model that supports tool/function calling. Example (adjust the model path and alias):

   **Windows**
   ```powershell
   .\llama-server.exe -m "C:\models\your-tool-capable-model.gguf" --host 127.0.0.1 --port 8080 --alias local-model --jinja -c 4096
   ```

   **Linux / WSL**
   ```bash
   ./llama-server -m /path/to/your-tool-capable-model.gguf --host 127.0.0.1 --port 8080 --alias local-model --jinja -c 4096
   ```

   The `--jinja` flag is important: llama.cpp documents it as enabling OpenAI-style function calling. The selected GGUF must also have a compatible chat template and be trained/tuned for tool use. If tool calls are malformed or never emitted, try a model with a known tool-use template or its recommended chat-template settings.

3. Confirm the server is responding. Open `http://localhost:8080/v1/models` in a browser or run:

   ```bash
   curl http://localhost:8080/v1/models
   ```

   The response contains the model ID. In the example above, `--alias local-model` sets that ID to `local-model`.

4. Set these values in `.env`:

   ```env
   AI_MODEL=llamacpp/local-model
   LLAMACPP_API_BASE=http://localhost:8080/v1
   LLAMACPP_API_KEY=sk-no-key-required
   ```

5. In a second terminal, start the Python app:

   ```bash
   python main.py
   ```

If you start the server on another host or port, update `LLAMACPP_API_BASE`. If you enable API-key authentication on `llama-server`, set `LLAMACPP_API_KEY` to the matching key. Do not expose an unauthenticated local model server to an untrusted network.

**Hardware note:** llama.cpp supports CPU and GPU inference, but performance depends on model size, quantization, context length, and available RAM/VRAM. Start with a small quantized GGUF and modest context size on systems with limited VRAM.

## Option C: Use a cloud model

Choose one provider, set its API key, and change `AI_MODEL` to the provider's LiteLLM model format.

**OpenAI**

```env
AI_MODEL=openai/<current-model-id>
OPENAI_API_KEY=your_openai_api_key
```

**Anthropic Claude**

```env
AI_MODEL=anthropic/<current-model-id>
ANTHROPIC_API_KEY=your_anthropic_api_key
```

**Google Gemini**

```env
AI_MODEL=gemini/<current-model-id>
GEMINI_API_KEY=your_gemini_api_key
```

**OpenRouter**

```env
AI_MODEL=openrouter/<provider>/<model-id>
OPENROUTER_API_KEY=your_openrouter_api_key
```

Replace the placeholders with model IDs currently available to your account. You only need the key for the provider selected. You can switch providers by changing `.env`; no changes to `main.py` or the product tool are required.

## Run the assistant

```bash
python main.py
```

Example questions:

```text
What is the price of the Samsung Galaxy S24?
How much does the Sony WH-1000XM5 cost?
Do you have the Pixel 9?
```

The first two should trigger the function. The last should result in a not-found response rather than an invented price.

## The tool-use loop, step by step

The important logic is in `ask_assistant()` in `main.py`.

1. **Define the tool.** `TOOLS` describes `get_product_price` to the model. Its JSON schema requires one string argument: `product_name`. The description tells the model what the function does and when to use it.
2. **Send the question and tool schema.** LiteLLM's `completion()` sends the conversation, available tool, and selected model. The model is selected through `AI_MODEL`.
3. **Model decides.** The model can return ordinary text or a `tool_calls` request. The model does not execute Python; it only requests the tool and supplies arguments.
4. **Application executes the function.** Python parses the arguments, checks the requested function name, and calls `get_product_price()`. The function reads `products.json` and returns structured data.
5. **Return the tool result.** Python appends a `tool` message with the matching `tool_call_id` and the function result. The ID connects the result to the model's original tool request.
6. **Model responds.** The updated conversation is sent back to the selected model. It uses the tool result to write a final answer. If it requests another tool call, the loop handles it. A maximum-round limit prevents an endless loop.

In short:

```text
User question
    ↓
Selected model receives question + tool schema
    ↓
Model returns tool_calls + arguments
    ↓
Python executes get_product_price()
    ↓
Python sends tool result back in conversation
    ↓
Model returns final answer
```

The loop is provider-independent at the application level. LiteLLM translates the common chat/tool-call format for the chosen provider. For llama.cpp, the app routes through its OpenAI-compatible `/v1` API. The model and its chat template still need to support tool calling.

## Run the tests

The local lookup tests do not make an LLM API request:

```bash
python -m unittest discover -s tests -v
```

## Important implementation details

- The model chooses whether to call the function; the application owns and executes the Python function.
- The application validates the tool name before dispatching it.
- Tool arguments are parsed as JSON; malformed arguments return an error result to the model.
- The loop has a maximum of five model/tool rounds.
- Provider credentials are read from environment variables, never hard-coded.
- The local catalog can be edited by adding products to `products.json`.

## Possible improvements

- Add product search by category or brand.
- Store products in SQLite instead of JSON.
- Add a second tool, such as `list_all_products`.
- Add logging, retries, and more robust provider-specific error handling.
- Build a small FastAPI interface.

## References

- [LiteLLM documentation](https://docs.litellm.ai/)
- [LiteLLM provider directory](https://docs.litellm.ai/docs/providers)
- [Ollama tool calling](https://docs.ollama.com/capabilities/tool-calling)
- [llama.cpp server and OpenAI-compatible API](https://github.com/ggml-org/llama.cpp/tree/master/tools/server)
- [llama.cpp function calling](https://github.com/ggml-org/llama.cpp/blob/master/docs/function-calling.md)
- [Anthropic tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)

#NEXLEVR

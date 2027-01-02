# ISCAD Chat Assistant

The ISCAD editor contains a chat assistant. You describe in plain language what you want to model or change, and a language model edits the model script, rebuilds the model, reads the error messages and corrects the script, much as a software developer works on source code. The assistant can also inspect the built geometry (dimensions, volume, named values) and look at the 3D view.

The assistant works with two kinds of language models:

-   **Claude** by Anthropic, through the Anthropic API (requires an API key; usage is billed per token).
-   **Any server with an OpenAI compatible interface**, in particular local models running on your own computer (Ollama, LM Studio, llama.cpp server, vLLM) or hosted services.

No training of the model is required. The assistant receives the ISCAD language documentation as part of its instructions and learns from the error messages of the rebuilds.

## Usage

Every model window has an **Assistant** tab next to the Notepad (right of the script editor). Each model window has its own conversation.

-   Type your request into the input field and press **Enter** (Shift+Enter starts a new line).
-   **Images** (photos, sketches, drawings) can be attached to a request: with the **Image...** button, by pasting an image or an image file (Ctrl+V) or by dragging image files into the input field. The attached images are shown as thumbnails above the input field (click one to remove it) and are sent with the next request, e.g. "Create a parametric model of the part in the photo". Large images are scaled down to 1568 pixels. This requires a model with image input (Claude; for local models, check *The model accepts images* in the settings).
-   While the assistant works, its progress is shown in the conversation: text, tool calls (e.g. `edit_script ✓`, `rebuild ✗` with the error message) and images of the 3D view.
-   The script editor is read-only during this time. **Stop** interrupts the assistant.
-   All changes of one request form **a single undo step**: Ctrl+Z in the script editor reverts everything the assistant changed for the last request.
-   **New chat** starts a new conversation (the script is not changed).
-   Below the conversation, the token usage and the estimated cost of the last request and of the whole conversation are displayed (the cost only for models with known prices).

You can continue to work on the script yourself between requests. The assistant is told when the script was changed and reads it again.

Examples of requests:

```text
Create a flange named `flange`: disc 160 mm diameter, 20 mm thick, bore 60 mm,
6 holes of 14 mm on a bolt circle of 120 mm.

Make the plate 150 mm long and add a second hole 25 mm from the right end.

The model does not build. Please fix it.

Replace the numbers by parameters with ?= so that the model can be used as a submodel.

What is the volume of `body` in cm³ and where is its center of gravity?
```

Hints:

-   Give names for new features ("named `plate`") and state positions and directions explicitly (e.g. "bottom face at z=0", "along +X"). Dimensions are in the units of the script (usually millimeters).
-   Ask the assistant to check its result ("check the dimensions", "show me the part from the top"). It then inspects the built feature or renders the 3D view.
-   For larger changes, describe one step at a time. Ambiguous requests (which face, which direction) are answered with a question.

### What the assistant can do

The assistant works with the following tools. It decides itself, which ones it uses:

| Tool | Function |
|---|---|
| `read_script` | read the script (or a range of lines) from the editor |
| `edit_script` | replace a unique text passage of the script |
| `write_script` | replace the complete script (only for new models or complete rewrites) |

Edits are checked before they are applied: an edit, which would make a correctly parsing script unparsable, is rejected and the model gets the parser error instead (the script stays unchanged). Scripts, which did not parse before (e.g. when the assistant is asked to fix them), are changed anyway, and the model is told whether they parse now.

For the first request of a conversation, the assistant looks up the most similar scripts in its example library (`share/iscad-assistant-examples`, short commented models of plates, hole patterns, revolutions, fillets, selections and others) and adds up to two of them to the request. Small models copy the syntax of a fitting example much more reliably than they apply the reference documentation.
| `rebuild` | rebuild the model (or the script up to a line), returns errors with line and column. Postprocessing actions which write files are not executed. |
| `list_commands`, `command_help` | signature and documentation of the feature commands |
| `list_library_models`, `read_library_model` | models of the ISCAD model library, used as examples |
| `list_symbols` | all scalars, vectors, datums and features of the built model with their values |
| `inspect_feature` | topology, volume, surface area, bounding box, center of gravity, subfeatures and named values of a built feature |
| `view_model` | renders the 3D view from a given direction (optionally with a highlighted feature) and returns the image. Only the feature geometry is shown (datum planes, axes, points and vectors are hidden). Your own view is restored afterwards. Only available for models which accept images. |

## Settings

The button **Settings...** below the conversation opens the configuration. The settings are stored in the user settings and apply to all model windows; changes take effect for the next request of the current conversation.

### Anthropic (Claude)

| Setting | Description |
|---|---|
| Model | e.g. `claude-opus-5-5` (default, most capable), `claude-sonnet-5-5` (about half the price), `claude-haiku-5-5` (cheapest, weaker in multi-step editing) |
| Effort | how thoroughly the model works: low, medium, high (default), xhigh, max. Higher effort uses more tokens. |
| API key | the key from the Anthropic Console |

To use Claude, you need an account in the [Anthropic Console](https://platform.claude.com) and an API key. API usage is billed per token, a Claude Pro or Max subscription does not include it. As a rough estimate, a typical request (several edit and rebuild steps) costs about 0.10–0.30 USD with Sonnet and about twice as much with Opus. The cost display in the assistant shows the actual usage.

The environment variable `ANTHROPIC_API_KEY` takes precedence over the key entered in the dialog. Note that a key entered in the dialog is stored **unencrypted** in the user settings.

### OpenAI compatible server (local models)

| Setting | Description |
|---|---|
| Server | presets for the base URL: Ollama, LM Studio, vLLM, llama.cpp server, OpenAI |
| Base URL | URL of the server including the version path, e.g. `http://localhost:11434/v1` |
| Model | the model name as known to the server. **Fetch models** queries the list of available models. |
| API key | optional (the environment variable `OPENAI_API_KEY` takes precedence) |
| Max. output tokens | limit per response, 0: server default |
| Context length | context window of the model on the server in tokens (Ollama: `OLLAMA_CONTEXT_LENGTH`, shown by `ollama ps`), 0: unknown. The assistant warns, when the conversation comes close to it. |
| Prices | USD per million input, cached input and output tokens, for the cost display (leave at 0 for local models) |
| The model accepts images | enables the `view_model` tool (and suppresses the warning when images are attached to a request). Only check this for models with image input, otherwise the requests fail. |
| Additional request parameters | JSON object, which is added to each request, e.g. `{"temperature": 0.2}` or, for gpt-oss on the llama.cpp server, `{"chat_template_kwargs": {"reasoning_effort": "high"}}` |

**Fetch models** also asks a llama.cpp server for its context size and fills in the context length.

The model must support tool calling (function calling).

### Common settings

| Setting | Description |
|---|---|
| System prompt | how much of the ISCAD documentation is given to the model: the full language and command reference (about 20000 tokens), the language reference without the command list (about 11000 tokens), none (the model then relies on `command_help`), or **on demand**: only the essentials of the language and a table of contents of the documentation (about 4500 tokens); the model reads further sections with the tool `read_reference` when it needs them |
| Tools | all tools, or a basic set (read, edit, write, rebuild, command help, inspect, read reference) for small models, which are confused by many tools |
| Show the system prompt in the chat | shows the instructions and documentation given to the model, and the offered tools, at the beginning of a conversation (in small, light gray text). Off by default. |
| Add similar examples | adds up to two fitting scripts of the example library to the first request (on by default) |

With Claude, use the full reference: it is cached after the first request and costs little. For local models with a small context window, use the on-demand reference.

### Context window warnings

A model only sees as much of the conversation as fits into its context window. Local servers like Ollama silently cut off the rest, and the model then loses its instructions or earlier results. The assistant shows a warning in the chat

- when the input of the model became shorter than in the previous step (the conversation only grows, so the server has cut off a part), and
- when the conversation uses more than 90 % of the configured context length.

Start a new conversation, choose a shorter reference, or increase the context window of the server.

## Local Models

Local models keep the model script and all other data on your computer. They are considerably weaker than large hosted models in multi-step editing, so check their results, and use the evaluation described below to find out, which tasks they handle reliably.

### Model Selection

The model has to fit into the memory of the graphics card together with the context (system prompt, script, conversation). Candidates (as of end of 2026):

| Hardware | Recommendation |
|---|---|
| 6–8 GB GPU, at least 32 GB RAM | Mixture-of-experts model with the experts in system RAM: **Qwen3-Coder 30B-A3B** (Q4_K_M, about 19 GB) or **gpt-oss-20b** (about 13 GB) |
| 6–8 GB GPU, less RAM | **Qwen3 8B** (Q4_K_M, about 5 GB) entirely on the GPU, with a short system prompt (reference "none") and the basic tool set |
| 24–32 GB GPU | **Qwen3.6 35B-A3B** or **Devstral Small 2** |

Mixture-of-experts models have many parameters but only use a small part of them (about 3 billion) per generated token. Therefore, they run at acceptable speed, even if most of their weights reside in system RAM.

Settings in the assistant for small local models: tools **basic**, system prompt **on demand** (or **none** with a context of 8k tokens), images off.

### Ollama

```bash
OLLAMA_FLASH_ATTENTION=1 OLLAMA_KV_CACHE_TYPE=q8_0 OLLAMA_CONTEXT_LENGTH=32768 \
OLLAMA_NUM_PARALLEL=1 OLLAMA_KEEP_ALIVE=30m ollama serve
ollama pull gpt-oss:20b
```

!!! warning
    Ollama uses a small context window by default and **silently truncates** longer input. The system prompt of the assistant is then cut off, and tool calls fail. Always set `OLLAMA_CONTEXT_LENGTH`: with the on-demand reference, the system prompt alone has about 8000 tokens and a request grows to about 15000 tokens, so use 32768. The quantized context cache (`OLLAMA_KV_CACHE_TYPE=q8_0`) halves its memory consumption.

-   `OLLAMA_NUM_PARALLEL=1`: the assistant sends one request at a time; parallel slots only take memory.
-   `OLLAMA_KEEP_ALIVE`: keeps the model loaded between requests. Then the server can reuse the processed system prompt (prompt cache) instead of processing it again with each step.
-   `ollama ps` shows, whether the model runs completely on the GPU. If a part runs on the CPU, generation becomes much slower; for mixture-of-experts models the llama.cpp server is then the better choice.

In the assistant settings, select the server preset "Ollama" and use **Fetch models**.

### llama.cpp Server

For mixture-of-experts models on a small GPU, the llama.cpp server is usually faster than Ollama, because it can keep exactly the expert weights in system RAM and everything else on the GPU:

Example: gpt-oss-20b on a GPU with 12 GB (tested with an RTX 5070 Ti laptop GPU, Vulkan backend):

```bash
llama-server -hf ggml-org/gpt-oss-20b-GGUF -hff gpt-oss-20b-MXFP4.gguf \
    --jinja -c 32768 -np 1 -fa on --host 0.0.0.0 --port 8080
```

-   `--jinja` is required for tool calling. llama.cpp then also constrains the tool calls of the model to valid JSON.
-   `-hf <repository>` downloads the model from Hugging Face. Give the file with `-hff`: repositories may contain further files (e.g. small draft models for speculative decoding), which cannot be loaded as model.
-   `-c 32768` is the context size, `-np 1` uses a single slot (the assistant sends one request at a time, and the prompt cache is reused).
-   Recent versions fit the model to the free GPU memory automatically and keep the rest in system RAM. Do not force all layers onto the GPU with `-ngl 99` if the model is almost as large as the GPU memory: the context cache then does not fit anymore. Alternatively, give `-ngl 99 --n-cpu-moe <n>`: the experts of n layers stay in system RAM (each layer of gpt-oss-20b about 0.4 GB).
-   The first lines of the log show the backend: `loaded CPU backend` only means, that llama.cpp runs without GPU. Distribution packages often contain only the CPU backend; install the Vulkan or CUDA backend package of the distribution (Debian/Ubuntu: `apt search libggml`) or build llama.cpp with `-DGGML_CUDA=ON`. The log then lists the GPU and its free memory.
-   On notebooks with hybrid graphics, let the desktop run on the integrated GPU, so that the whole memory of the dedicated GPU is free for the model.
-   The option names change between llama.cpp versions; check `llama-server --help`.

In the assistant settings, select the server preset "llama.cpp server".

## Data Privacy

With each request, the following data is sent to the configured server: the ISCAD documentation (system prompt), the conversation, the model script (complete or in parts), the results of the tool calls (e.g. error messages, dimensions, names of library models), images you attach to a request and, if enabled, images of the 3D view.

When using a hosted service, this data leaves your computer. Check whether this is permitted for the model you are working on. With a local server, all data stays on your computer.

### Network connection

The assistant connects through libcurl, with the TLS library and certificate store of the operating system. A proxy is taken from the usual environment variables (`https_proxy`, `http_proxy`, `no_proxy`). If you use a local server, add it to `no_proxy`, e.g. `no_proxy=localhost,127.0.0.1,myserver`.

## Evaluation of Models

The program `iscad-assistant-eval` runs a set of modeling tasks with a language model without the graphical editor, builds the resulting scripts and checks the geometry automatically. It is used to compare models, settings and changes of the assistant's instructions.

```bash
# check the task definitions (initial scripts and reference solutions), no model required
iscad-assistant-eval --validate

# Claude (ANTHROPIC_API_KEY must be set)
iscad-assistant-eval --model claude-sonnet-5-5

# local model
iscad-assistant-eval --provider openai --base-url http://localhost:11434/v1 \
    --model qwen3-coder:30b --tools basic --reference basic --timeout 3600 --repeat 2
```

| Option | Description |
|---|---|
| `--tasks <dir>` | task directory (default: `share/insight/iscad-assistant-eval` of the installation, or the environment variable `ISCAD_ASSISTANT_EVAL_TASKS`) |
| `--list` | list the tasks |
| `--validate` | build the initial scripts and the reference solutions and apply the checks to the solutions |
| `--filter <regex>` | run only tasks, whose id or category matches |
| `--provider anthropic\|openai` | type of server |
| `--model`, `--base-url`, `--api-key` | model and server (as in the settings dialog) |
| `--effort <level>` | Anthropic: effort |
| `--max-tokens`, `--price-input`, `--price-output`, `--price-cached` | OpenAI compatible server: output limit and prices |
| `--context-length <n>` | OpenAI compatible server: context window of the model, for the warnings |
| `--reference full\|basic\|ondemand\|none` | documentation in the system prompt |
| `--print-system-prompt` | print the system prompt of the selected reference level and exit |
| `--tools full\|basic` | tool set |
| `--repeat <n>` | run every task n times (results vary between runs) |
| `--max-steps <n>` | maximum number of model responses per task (default 40) |
| `--timeout <s>` | maximum time per task (default 900 s; increase for slow local models) |
| `--extra-request <json>` | OpenAI compatible server: additional request parameters (as in the settings dialog) |
| `--examples <n>` | number of similar examples added to the first request (default 2, 0: none) |
| `--show-examples` | print the examples selected for each task and exit |
| `--check-examples` | build all scripts of the example library and print their components and exit |
| `--build-timeout <s>` | maximum time of a single model build or inspection (default 120 s); degenerate geometry can make the geometry kernel hang |
| `--view-model` | offer the `view_model` tool (off-screen renders of the model) also with `--tools basic`; only for models with image input. Without this option, `view_model` is disabled in the evaluation |
| `--no-judge` | skip the `visual_similarity` checks |
| `--judge-provider`, `--judge-model`, `--judge-base-url`, `--judge-api-key`, `--judge-extra-request` | judge model for the `visual_similarity` checks. Without these options, the model under test judges its own result. If only some of them are given, the others are taken from the model under test |
| `--judge-solutions` | calibrate the judge: judge the reference solutions and, as a negative control, boxes of their size, print the scores and exit (with `--repeat n`, n times) |
| `--renders <dir>` | directory for the renders of the `visual_similarity` checks (default `<prefix>-renders`) |
| `--out <prefix>` | output file names |

Each run writes two reports: `<prefix>.md` with the pass rate per task category and a table of all tasks (steps, tool calls, tokens, largest input of a single step, cost, time, failed checks and context window warnings), and `<prefix>.json` with all results including the complete conversations and final scripts. The conversations show, where a model fails, e.g. because of wrong ISCAD syntax or because it loses track of the task.

### Tasks

The supplied tasks cover the categories *create* (new models), *modify* (changes of existing scripts), *fix* (broken scripts), *refactor* and *inspect* (questions about the model). Each task is a JSON file:

```json
{
  "id": "create_tube",
  "category": "create",
  "description": "hollow cylinder",
  "prompt": "Create a tube named `tube` along the Z axis from z=0 to z=200, with an outer diameter of 50 mm and a wall thickness of 5 mm.",
  "script": "",
  "solution": "tube: Cylinder(O, ax 200*EZ, 50, 40);\n",
  "checks": [
    {"type": "builds"},
    {"type": "feature", "feature": "tube", "volume": 141371.669,
     "bbox_size": [50, 50, 200], "bbox_min": [-25, -25, 0]}
  ]
}
```

| Field | Description |
|---|---|
| `id`, `category`, `description` | identification |
| `prompt` | the request to the assistant |
| `script` or `script_file` | the initial script (inline, or a file relative to the task file) |
| `images` | images attached to the request (JPEG, PNG, WebP or GIF files relative to the task file; needs a model with image input) |
| `start_builds` | `false` for tasks, whose initial script is broken on purpose |
| `solution`, `solution_answer` | reference solution (script and answer), used by `--validate` |
| `max_steps` | step limit for this task |
| `checks` | list of checks, all must pass (except the informational `visual_similarity`) |

| Check | Parameters | Passes, if |
|---|---|---|
| `builds` | | the final script builds without error |
| `feature` | `feature` (name or `*` for any feature, `component`: only components), `volume`, `area`, `bbox_size`, `bbox_min`, `bbox_max`, `cog`, `n_solids`, `n_faces`, ranges `n_solids_range`, `n_faces_range`, `largest_dim_range` (`[min, max]`), `sorted_bbox_ratios` (`[[min, max], [min, max]]`: second and third largest bounding box dimension divided by the largest, independent of the orientation) | the feature has all given properties |
| `feature_count` | `min`, `max`, `component` | the number of built features is in range |
| `scalar` | `name`, `value` | the scalar symbol has the value |
| `script_contains`, `script_not_contains` | `text` | the script contains (not) the text |
| `script_matches`, `script_not_matches` | `regex` | the script matches (not) the regular expression |
| `script_unchanged` | | the script was not modified |
| `script_match_count` | `regex`, `min`, `max` | the number of matches of the regular expression is in range (e.g. number of numeric parameters) |
| `parameter_variation` | `parameter`, `factor` (default 1.2), `feature`, `largest_dim_rate` (`[min, max]`), `allow_proportional` (default true) | the definition `parameter = <number>;` is scaled, the model still builds and the change of the largest dimension of the feature per change of the parameter is in range (or, with `allow_proportional`, the whole feature scales with the parameter); the script is restored afterwards |
| `visual_similarity` | `feature`, `views` (default `["iso"]`), `object` (short description of the depicted object) | informational, it does not affect the pass/fail result: the feature is rendered off-screen from the views, and a judge model compares the renders with the task's `images`. It rates the overall shape, the proportions and the presence and arrangement of the characteristic features with a score from 0 to 10, and ignores absolute size, colours, text and small details. If the final script does not build, the score is 0. If the judge fails, there is no score. The report shows the scores per task and their mean |
| `answer_number` | `value` | the final answer contains the number |
| `answer_contains` | `text` | the final answer contains the text (case insensitive) |

Numeric values are compared with a relative tolerance of 0.5 % and an absolute tolerance of 0.02 (options `rel_tol`, `abs_tol`). Bounding boxes are computed from a tessellation of the geometry and slightly underestimate curved shapes; their tolerance is at least 1 % of the largest dimension (`bbox_rel_tol`). Every check can have a `description`, which is shown in the report.

To add a task, put a new JSON file into the task directory, name the features to be checked in the prompt, add a reference solution and run `--validate`.

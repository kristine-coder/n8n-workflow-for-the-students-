# Step-by-step guide: the n8n city classifier

This guide assumes you have never used n8n before. Read it from top to bottom once, then use it as a checklist.

---

## Part 1 - What is n8n?

n8n (say "n-eight-n") is a tool for building **automations by connecting boxes**. You do not write a program; you draw one.

| Word | Meaning |
|---|---|
| **Workflow** | The whole picture: all boxes and arrows. Our workflow is "City Student-Friendliness Classifier (English)". |
| **Node** | One box. Each node does exactly one job (read files, ask the AI, save a file, ...). |
| **Connection** | An arrow between two nodes. Data flows along the arrows from left to right. |
| **Item** | One "package" of data that travels through the workflow. In our case: **one item = one PDF**. 14 PDFs = 14 items. Every node processes every item. |
| **JSON data** | The text fields of an item, for example `fileName: "leipzig_guide.pdf"` or `model_class: "very_student_friendly"`. |
| **Binary data** | The actual file attached to an item (here: the PDF itself). |
| **Expression** | A small formula in double curly braces, for example `{{ $json.fileName }}`. n8n replaces it with the value of that field for each item. `$json` means "the JSON data of the current item". |
| **Credential** | A saved password or API key (here: the OpenRouter API key). It is stored encrypted in n8n, not in the workflow file. |
| **Execution** | One run of the workflow. |

---

## Part 2 - Start n8n

1. Open **PowerShell** (Windows key, type `powershell`, Enter).
2. Type:
   ```powershell
   n8n start
   ```
3. Wait until you see `Editor is now accessible via: http://localhost:5678`.
4. Open **http://localhost:5678** in your browser and log in with your n8n account (the one you created when you first started n8n).
5. **Keep the PowerShell window open.** If you close it, n8n stops.

---

## Part 3 - Open (or import) the workflow

The workflow is already imported. On the **Overview** page, open **City Student-Friendliness Classifier (English)**.

> There are also two older workflows called "City Student-Friendliness Classifier" (without "(English)"). They use German class names. Archive or delete them so you don't open the wrong one by accident: hover over the workflow, click the three dots, then **Archive** or **Delete**.

If you ever need to import it again (for example on a group member's laptop):

1. Click **Create workflow** (or the `+` button).
2. Click the three dots in the top right, then **Import from File...**
3. Choose `n8n/city-classifier-workflow.json` from this project folder.

> On another laptop, the file paths contain `C:/Users/USER/...`. Change `USER` to that person's Windows user name in the nodes "Read PDFs from inbox", all "Save to ..." nodes and "Save results table". Or change `CITIES_DIR` in `scripts/build_workflow.py` and run it again.

---

## Part 4 - Connect the language model (API key)

Your OpenRouter credential is already saved and connected. If you see a red warning on the node **OpenRouter Chat Model**:

1. Go to https://openrouter.ai, log in, open **Keys**, and create a key. **Set a credit limit** on the key (the assignment requires a spending limit).
2. In n8n, double-click **OpenRouter Chat Model**.
3. Under **Credential to connect with**, choose **Create new credential**, paste the key, and click **Save**.

We use the model `nvidia/nemotron-3.5-lightning:free`. It costs nothing, but free models have rate limits and are slower.

---

## Part 5 - Run the workflow

1. Put the PDFs into `C:\Users\USER\.n8n-files\cities\inbox`. (They are already there. To recreate them, run `python scripts/make_pdfs.py` in the project folder.)
2. Click **Execute workflow** at the bottom of the canvas.
3. Watch the nodes: a spinning icon means "working", a green check means "done". The number on each arrow, for example `14 items`, shows how many PDFs went through.
4. The node **Classify city (LLM)** takes the longest. With the free model this is **between 30 seconds and 3 minutes per PDF, so 10 to 30 minutes for all 14**, depending on how busy OpenRouter's free servers are. This is normal. The free model "thinks" (about 1,000 hidden reasoning tokens) before it answers.
   For a live demo, put only 2-3 PDFs into the inbox folder, so the run finishes in a few minutes.
5. When everything is green, double-click any node to see its input (left) and output (right). Good screenshots for the slides: **Edit Fields** (shows file name, city and class) and **Switch by class** (shows how many items went to which output).

**Tip for the presentation:** run it once before the presentation. If the lecturer asks you to run it live, you can open the PDF folder and the result folders to show the files appearing.

### Where are the results?

- The PDFs are copied into one folder per class:
  `C:\Users\USER\.n8n-files\cities\very_student_friendly`, `...\partly_student_friendly`, `...\hardly_student_friendly`, `...\not_student_friendly`, `...\insufficient_information`, `...\needs_review`
- A results table is saved as `C:\Users\USER\.n8n-files\cities\results\classification_results.csv` (open it with Excel).
- Then run the statistics script in the project folder:
  ```powershell
  cd "C:\Users\USER\cities ai"
  python scripts/analyze_results.py
  ```
  It creates `results/results_table.csv` and `results/summary.md` with accuracy, a confusion table, PDFs per class and the city ranking.

> Before a new run, empty the class folders. Otherwise files from older runs stay there.

---

## Part 6 - Every node explained

The workflow, from left to right:

```text
Start --> Read PDFs from inbox --+--------------------------------------------+
                                 |                                            v
                                 +--> Extract text from PDF --> Classify city (LLM) --> Merge PDF and answer --> Edit Fields --+--> Switch by class --> 6 x "Save to <class>"
                                                                      ^                                                   |
                                                             OpenRouter Chat Model                                        +--> Convert results to CSV --> Save results table
```

### 1. Start (Execute workflow) - *Manual Trigger*
- **Job:** starts the workflow when you click "Execute workflow".
- **Why:** the assignment asks for a workflow started by hand. Your lecturer's example used a *Schedule Trigger* (runs automatically at a time interval); we replaced it, because we want to run it on request.

### 2. Read PDFs from inbox - *Read/Write Files from Disk*
- **Job:** reads every file that matches `C:/Users/USER/.n8n-files/cities/inbox/*.pdf`. `*.pdf` means "every file ending in .pdf".
- **Output:** 14 items. Each item has the PDF as binary data and JSON fields like `fileName`.
- **Why the `.n8n-files` folder?** For security, n8n may only read and write files inside this folder by default.
- **Two arrows leave this node:** one goes to the text extraction and the AI; the other goes straight to the Merge node, carrying the original PDF so we can save it later.

### 3. Extract text from PDF - *Extract from File*
- **Job:** turns the PDF file into plain text. Output field: `text`.
- **Why:** a language model reads text, not PDF files.
- (In the n8n log you may see the warning `standardFontDataUrl`. It is harmless: the text is still extracted.)

### 4. Classify city (LLM) - *Basic LLM Chain*
- **Job:** sends our prompt plus the PDF text to the language model, one PDF at a time, and receives the answer.
- **Prompt:** see `docs/02-prompt.md`. At the end of the prompt is `{{ $json.text }}`, which n8n replaces with the text of the current PDF.
- **Batching:** batch size 1 and 3 seconds pause between requests, so the free model's rate limit is not exceeded.
- **Error handling (node Settings tab):** "Retry On Fail" is on (3 tries, 5 seconds apart), and "On Error" is set to "Continue". If a call still fails (for example the internet drops), the run does not crash: that PDF gets no class and ends up in the `needs_review` folder, with the error message in `model_answer`.
- **Output:** a field `text` containing one line like
  `A=2; B=1; C=1; D=2; E=2; F=2; TOTAL=10; CLASS=very_student_friendly`

### 5. OpenRouter Chat Model - *sub-node*
- **Job:** the actual language model. It is plugged into the LLM Chain from below (the dashed "Model" connection). The chain decides *what* to ask, and this node decides *which* model answers.
- **Settings:** model `nvidia/nemotron-3.5-lightning:free`, temperature 0 (temperature 0 makes the answers as consistent as possible).
- **Why OpenRouter:** one API key gives access to many models, which makes it easy to compare models.

### 6. Merge PDF and answer - *Merge (combine by position)*
- **Job:** joins two streams into one: input 1 has the original PDF file and file name, input 2 has the model's answer.
- **"By position"** means: item 1 from input 1 joins item 1 from input 2, item 2 joins item 2, and so on. This works because the order of the PDFs never changes.
- **Why needed:** after text extraction and the AI step, the original PDF file and the file name are no longer in the data. But we need both to save the file.

### 7. Edit Fields (keep class and file name) - *Edit Fields (Set)*
- **Job:** keeps only the data we need and cleans the model answer. It creates:
  - `city`: taken from the file name (`leipzig_guide.pdf` becomes `Leipzig`)
  - `model_class`: the class label found in the answer. The expression searches the answer for one of the five allowed labels and takes the last one found (the `CLASS=` part is at the end). If no label is found, it uses `needs_review`.
  - `model_answer`: the full answer with all ratings, so we can explain every decision.
  - `fileName`: kept from the input, plus the PDF file (option "Strip Binary Data" is switched **off**, otherwise the PDF would be lost).
- **Why:** language models sometimes add spaces, capital letters or extra words. Cleaning the answer here makes the Switch reliable.

### 8. Switch by class - *Switch*
- **Job:** sends every item to one of six outputs. Rule: `model_class` **is equal to** `very_student_friendly` goes to output 1, and so on for the five classes.
- **Fallback output `needs_review`:** if the class matches none of the rules, the file is not lost; it goes to the sixth output.
- **Important:** the labels in the prompt, in the Edit Fields expression, in the Switch rules and in the folder names are **exactly the same**. If one letter is different, a file ends up in the wrong place or nowhere.

### 9. Save to <class> - *Read/Write Files from Disk (write)*, six nodes
- **Job:** writes the PDF into the folder of its class, for example `.../cities/very_student_friendly/leipzig_guide.pdf`. The file name comes from the expression `{{ $json.fileName }}`.

### 10. Convert results to CSV - *Convert to File*
- **Job:** turns all 14 items (file name, city, model class, model answer) into **one** CSV table.

### 11. Save results table - *Read/Write Files from Disk (write)*
- **Job:** saves the table as `.../cities/results/classification_results.csv`. This is how we "keep the results" (assignment step 5).

---

## Part 7 - What we changed compared to the lecturer's example

| Lecturer's example (job applicants) | Our workflow (cities) | Why |
|---|---|---|
| Prompt and class labels in German | English prompt and labels (`very_student_friendly`, ...) | English-speaking class; one language everywhere avoids mismatches |
| Schedule Trigger | Manual Trigger | The assignment asks for a workflow started by hand |
| Unused Gemini "Analyze document" node | Removed | It was not connected to anything |
| No Edit Fields node | Edit Fields node that cleans the answer | Suggested by the assignment; makes the Switch reliable |
| Switch rule "contains" | Switch rule "is equal to" + fallback output | Stricter; no file can get lost |
| 4 classes | 5 classes (+ `needs_review` folder) | Extra class for texts without enough facts |
| Model answers only the label | Model answers ratings A-F + total + label | Every decision can be explained |
| No results table | CSV results table + statistics script | Assignment step 5, and bonus points for statistics |

---

## Part 8 - Common problems

| Problem | Cause | Fix |
|---|---|---|
| "Access to the file is not allowed" | File outside `.n8n-files` | Keep all PDFs and folders inside `C:\Users\USER\.n8n-files\cities` |
| "No files found" / 0 items | Wrong path or no PDFs | Check that the PDFs are in `...\cities\inbox` |
| Red warning on OpenRouter Chat Model | Credential missing | See Part 4 |
| Error 429 "rate limit" | Too many free requests | Wait a few minutes, or put a few dollars on OpenRouter (with a limit) |
| A file is in `needs_review` | The model gave no valid label | Open the node "Edit Fields" and read `model_answer` |
| LLM step seems stuck | The free reasoning model is slow | Wait. About 30-45 seconds per PDF is normal |

---

## Part 9 - Questions the lecturer might ask

- **"Why do you need the Merge node?"** The LLM output only contains the answer. The Merge node brings back the original PDF and file name, so we can save the file into its class folder.
- **"What happens if the model answers something unexpected?"** Edit Fields finds no valid label, sets `needs_review`, and the Switch fallback output saves the file into the `needs_review` folder. Nothing gets lost.
- **"Why temperature 0?"** To make the answers as consistent as possible, so a repeated run gives the same result.
- **"Where does the text go? Data protection?"** The PDF text is sent to OpenRouter and then to the model provider (NVIDIA). For real documents with personal data this would need a data-processing agreement or a local model (for example via Ollama). We only use invented or public texts.
- **"Why not let the model decide freely?"** Fixed criteria and thresholds make the result reproducible and explainable. The ratings A-F in the answer show *why* a city got its class.

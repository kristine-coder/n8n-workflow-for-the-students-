# Presentation outline (10 minutes)

Follows the structure suggested in the assignment. Write the final slide text in your own words. The numbers for slides 6 and 7 come from `results/summary.md`.

| No. | Slide | Time | Who |
|---|---|---|---|
| 1 | Question and motivation | 1 min | |
| 2 | Data | 1 min | |
| 3 | Classes and criteria | 1 min | |
| 4 | Prompt | 2 min | |
| 5 | Pipeline (n8n) | 2 min | |
| 6 | Results | 2 min | |
| 7 | Limits and conclusion | 1 min | |

---

## 1. Question and motivation
- Choosing a study city: information about housing, visas, language, transport, safety and jobs is spread over many documents.
- Idea: a language model reads every document and gives each city a class, with the same rules for every city.
- Who benefits: international students, university international offices, student advisors.

## 2. Data
- 14 PDFs about 12 cities: Leipzig, Vienna, Krakow, Budapest, Lisbon (2 PDFs), Munich (2 PDFs), Dublin, Milan, Athens, Zurich, and two invented cities (Portvale, Northbridge).
- All texts were written by us as short fictional city profiles with approximate figures: no personal data.
- Mix of clear cases (Vienna, Portvale), borderline cases (Budapest, Leipzig) and difficult cases:
  - **lisbon_blog**: very positive tone, but negative facts
  - **munich_blog**: very negative tone, but positive facts
  - **northbridge_guide**: tourist marketing text without any facts

## 3. Classes and criteria
- Six criteria A-F (housing, visa, language, transport, safety, jobs/support), each rated 2 / 1 / 0 / N.
- Total 0-12 gives the class: very (10-12), partly (7-9), hardly (4-6), not (0-3); 3 or more N gives insufficient_information.
- Knock-out: housing = 0 or visa = 0 means at most "partly".
- Show the table from `docs/01-classes-and-criteria.md`.

## 4. Prompt
- Show a shortened version of the prompt (`docs/02-prompt.md`).
- Explain the design ideas: fixed thresholds, "when in doubt choose lower", "facts beat tone", one-line answer format with the ratings visible.
- Example answer: `A=2; B=1; C=1; D=2; E=2; F=2; TOTAL=10; CLASS=very_student_friendly` (Leipzig)

## 5. Pipeline (n8n)
- Screenshot of the whole workflow.
- One sentence per node (see `docs/00-step-by-step-guide.md`, Part 6).
- Mention the improvements compared to the lecturer's example: Edit Fields node, "equals" instead of "contains", fallback output `needs_review`, retries, results CSV.

## 6. Results
- Results table: file, city, expected class, model class, match (`results/summary.md`).
- **Agreement: 13 of 14 PDFs (93%).**
- PDFs per class (model): very 4, partly 5, hardly 3, not 1, insufficient 1, needs_review 0. Make a bar chart.
- City ranking (very=3 ... not=0, average over the PDFs of a city): Krakow, Leipzig, Vienna 3.0; Munich 2.5; Budapest, Dublin, Lisbon 2.0; Athens, Milan, Zurich 1.0; Portvale 0.0.
  - Plausible? Cheap, well-organised cities rank first; famous but expensive cities (Zurich, Milan) rank low. Munich gets 2.5 because the blog post reports a cheap dorm room.
- Difficult cases:
  - **munich_blog** (negative tone, good facts): correctly `very`, so the tone did not fool the model.
  - **northbridge_guide** (no facts): correctly `insufficient_information`.
  - **lisbon_blog** (positive tone, bad facts): the only wrong case. The model rated the facts correctly (A=0, B=0) and computed TOTAL=5, but then wrote `partly` instead of `hardly` (5 belongs to 4-6). So the cause was **not the text and not the tone**, but the last step of the prompt: mapping the total to a class.
    (One small difference: the model rated transport D=2, while we rated 1, because the blog says "cheap" without giving a discount size.)

## 7. Limits and conclusion
- The texts are short and invented; real documents are longer and contradict each other.
- Thresholds (for example 450 EUR) are our own choice; other students may weigh criteria differently.
- Free model: slow (30 s to 3 min per PDF) and rate-limited; a paid model would be faster.
- Data protection: the text is sent to OpenRouter and NVIDIA, so this is OK for public texts but not for real personal documents without a local model.
- Improvements: more real sources per city, comparing two models, and **letting code compute the class from the ratings A-F** in the Edit Fields node. The lisbon_blog error shows that language models are good at reading but less reliable at following number rules.

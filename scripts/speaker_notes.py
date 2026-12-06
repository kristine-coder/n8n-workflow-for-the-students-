"""Speaker notes for the presentation (one entry per slide, in slide order).

Used by make_presentation.py, which puts them into the PowerPoint notes and
also writes them as a printable Word document.

Text in [square brackets] is a stage direction: do it, don't say it.
"""

SPEAKERS = ["Speaker 1", "Speaker 2", "Speaker 3", "Speaker 4"]

NOTES = [
    {
        "slide": "Where should I study?",
        "speaker": "Speaker 1",
        "time": "0:15",
        "text": [
            "Good morning everyone. We are [name], [name], [name] and [name].",
            "Our project answers one question: where should an international student study? "
            "We built an n8n pipeline that reads documents about cities and rates how student-friendly each city is.",
        ],
    },
    {
        "slide": "Question and motivation",
        "speaker": "Speaker 1",
        "time": "0:45",
        "text": [
            "All of us are international students, so we know the problem from our own experience. "
            "Before you choose a city, you have to read city websites, university guides, housing portals and student blogs. "
            "Every source uses different words, and nobody has time to read all of them.",
            "So our question was: can a language model do the reading for us, using rules that are the same for every city?",
            "[Point to the three boxes on the right.] This helps students who want a quick, fair overview, "
            "international offices who want consistent advice, and basically anyone who has to sort many documents.",
        ],
    },
    {
        "slide": "Data: 14 PDFs about 12 cities",
        "speaker": "Speaker 1",
        "time": "1:00",
        "text": [
            "For the data, we wrote 14 short PDFs about 12 cities ourselves. "
            "The figures are approximate and there is no personal data in them.",
            "[Point to the table.] We mixed different types on purpose: clear positive cases like Vienna, "
            "borderline cases like Budapest, famous but expensive cities like Zurich, and clearly negative cases, "
            "including one invented city called Portvale.",
            "[Point to the cards on the right.] We also added three tricky documents to test the model. "
            "The Lisbon blog post is very enthusiastic, but the facts are bad. "
            "The Munich blog post is very negative, but the facts are good. "
            "And Northbridge is just a tourist text with no useful facts at all.",
            "Every guide covers the same six topics, which brings us to our criteria. [Hand over to Speaker 2.]",
        ],
    },
    {
        "slide": "Classes and criteria",
        "speaker": "Speaker 2",
        "time": "1:10",
        "text": [
            "Thank you. Every PDF is checked against six criteria: housing, visa, language, transport, safety, "
            "and jobs plus university support.",
            "Each criterion gets 2 points if it is clearly good, 1 if it is mixed, and 0 if it is bad. "
            "If the text does not mention it at all, it gets N. [Point to the right column of the table.] "
            "For example, housing only gets 2 points if a room costs at most 450 euros and is easy to find.",
            "[Point to the coloured labels.] The total goes from 0 to 12 and decides the class: "
            "10 or more is very student-friendly, 7 to 9 is partly, 4 to 6 is hardly, and 0 to 3 is not student-friendly.",
            "Two special rules: if 3 or more criteria are missing, we say insufficient information instead of guessing. "
            "And if housing or visa is zero, a city can be at most partly student-friendly.",
        ],
    },
    {
        "slide": "The prompt",
        "speaker": "Speaker 2",
        "time": "1:20",
        "text": [
            "[Point to the dark box.] This is our prompt. The full text is in our documentation, so anyone can reproduce our results.",
            "The most important idea: we do not ask the model for its opinion. We give it a strict procedure in three steps. "
            "Step 1: rate the six criteria with fixed thresholds. "
            "Step 2: add up the points and apply the rules. "
            "Step 3: answer in exactly one line.",
            "We added two rules for difficult cases. First, if the model is unsure between two ratings, it must take the lower one. "
            "Second, it must ignore the tone of the text: only facts count. That one is for the blog posts.",
            "[Point to the example answer.] Here you can see a real answer for Leipzig. "
            "Because the ratings are in the answer, we can always check why a city got its class.",
            "We used a free NVIDIA model through OpenRouter, with temperature 0 so the answers are as consistent as possible. "
            "Now [Speaker 3] will show you how the pipeline works. [Hand over.]",
        ],
    },
    {
        "slide": "The n8n pipeline",
        "speaker": "Speaker 3",
        "time": "2:00",
        "text": [
            "Thank you. This is our n8n workflow. In n8n, one item travels through the workflow per PDF, "
            "so every node processes all 14 PDFs.",
            "[Point to each box from left to right.] "
            "We start the workflow by hand with the manual trigger. "
            "The first node reads all PDFs from our inbox folder. "
            "Extract from File turns each PDF into plain text, because a language model cannot read PDF files directly.",
            "Then comes the main step: the Basic LLM Chain sends our prompt plus the text to the model. "
            "[Point to OpenRouter.] The model itself is connected from below. "
            "The chain sends one PDF at a time with a short pause, because the free model has a rate limit, "
            "and it automatically retries up to three times if a request fails.",
            "[Point to the dashed line.] After the AI step, the original PDF is no longer in the data, "
            "so this dashed path carries it around the AI step. The Merge node joins the PDF and the answer again by position.",
            "Edit Fields takes the class label out of the answer and keeps the city and the file name. "
            "Finally, the Switch sends every PDF into the folder of its class. "
            "[Point to the coloured labels.] If the model answers something unexpected, the file goes to needs review, so nothing gets lost. "
            "At the same time, all results are saved in a CSV table.",
            "Compared to the example from class, we added the Edit Fields node, exact matching instead of 'contains', "
            "the fallback folder, retries and the results table.",
        ],
    },
    {
        "slide": "Results: expected class vs. model class",
        "speaker": "Speaker 3",
        "time": "0:50",
        "text": [
            "Now the results. Important: we wrote down our own expected class for every PDF before we ran the model, "
            "so we could not adapt our judgement to its answers.",
            "[Point to the table.] Green to red shows the class. In 13 of 14 cases, the model gave the same class as we did. "
            "[Point to the circle.] That is 93 percent agreement.",
            "Also, no file ended up in needs review, so the model always kept to our answer format.",
            "The only mismatch, marked in red, is the Lisbon blog post. We will come back to it in a moment. "
            "[Hand over to Speaker 4.]",
        ],
    },
    {
        "slide": "Results: classes and city ranking",
        "speaker": "Speaker 4",
        "time": "1:00",
        "text": [
            "Thank you. [Point to the left chart.] Here you see how many PDFs ended up in each class: "
            "four very, five partly, three hardly, one not, and one with insufficient information.",
            "[Point to the right chart.] For the ranking, we gave each class points: 3 for very down to 0 for not, "
            "and took the average over all PDFs of a city.",
            "Krakow, Leipzig and Vienna are on top: affordable or well organised, with good transport and support. "
            "Munich gets 2.5, because its blog post describes a cheap dorm room, while the general guide talks about expensive private rooms.",
            "Famous cities like Zurich and Milan are near the bottom because of very high rents and slow or restricted permits. "
            "We think this ranking is plausible for international students on a budget, but of course it depends on our thresholds.",
        ],
    },
    {
        "slide": "Difficult cases: what did the model do?",
        "speaker": "Speaker 4",
        "time": "0:45",
        "text": [
            "[Point to the first two cards.] The difficult cases went well. The negative Munich blog post was still rated "
            "very student-friendly, so the tone did not fool the model. Northbridge correctly got insufficient information.",
            "[Point to the red card.] The Lisbon blog post was the only error, and it is interesting. "
            "The model read the facts correctly and even calculated the right total of 5, which means hardly. "
            "But then it wrote partly. So the mistake was not in reading the text but in applying a number rule. "
            "We could fix this by letting n8n compute the class from the ratings with a simple formula.",
        ],
    },
    {
        "slide": "Limits and conclusion",
        "speaker": "Speaker 4",
        "time": "0:55",
        "text": [
            "Of course our project has limits. Our texts are short and invented, and the thresholds are our own choice. "
            "The free model was slow, between 30 seconds and 3 minutes per PDF. "
            "And because the text is sent to OpenRouter and NVIDIA, this is fine for public texts, but not for personal documents.",
            "[Point to the dark box.] Our conclusion: with clear rules, a free language model sorted 13 of 14 documents correctly "
            "and was not fooled by tone. It is very good at reading, but rules with numbers are better done by code.",
            "Thank you for listening. We are happy to answer questions or run the workflow for you.",
        ],
    },
]

QUESTIONS = [
    ("Why do you need the Merge node?",
     "The output of the AI step only contains the model's answer. The Merge node brings back the original PDF and the "
     "file name, so the Switch can save the file into the right folder."),
    ("What happens if the model answers something unexpected?",
     "Edit Fields finds no valid label and sets 'needs_review'. The Switch has a fallback output for that, "
     "so the file is saved into the needs_review folder. No file gets lost."),
    ("What happens if the internet connection drops during a run?",
     "The LLM node retries three times. If it still fails, it continues anyway and that PDF goes to needs_review "
     "with the error message, so the rest of the run still finishes."),
    ("Why temperature 0?",
     "Temperature controls randomness. With 0, the model gives the most consistent answers, so a repeated run should give the same classes."),
    ("Why did you write the PDFs yourselves?",
     "The assignment allows invented content. This way we have no copyright or personal-data problems, and we could "
     "build clear, borderline and difficult cases on purpose to test the model."),
    ("Isn't 93 percent too good, since you wrote the texts and the rules?",
     "Partly yes: our texts are clean and cover exactly our six criteria. Real documents would be harder. "
     "That is why we included the difficult cases, and why we list it as a limit."),
    ("Where does the data go? Could you use this for real documents?",
     "The text goes to OpenRouter and then to NVIDIA. For public or invented texts that is fine. For real personal "
     "documents you would need a data-processing agreement or a local model, for example with Ollama."),
    ("Why 'equals' in the Switch and not 'contains' like in the class example?",
     "'Contains' can match the wrong class if a label appears inside a longer text. Edit Fields first extracts "
     "exactly one clean label, so 'equals' is stricter and safer."),
    ("Why did the run take so long?",
     "We use a free reasoning model. It 'thinks' with about 1,000 hidden tokens before answering, and free servers "
     "are slower and rate-limited. A paid model would take a few seconds per PDF."),
]

LIVE_DEMO = [
    "Before the presentation: start n8n with 'n8n start' in PowerShell and log in at http://localhost:5678.",
    "Keep only 2-3 PDFs in C:\\Users\\USER\\.n8n-files\\cities\\inbox for the demo (the free model needs up to a few minutes per PDF).",
    "Empty the class folders, so the audience can see the files appear.",
    "Open the workflow 'City Student-Friendliness Classifier (English)' and click 'Execute workflow'.",
    "While it runs, explain the nodes. When it is done, double-click 'Edit Fields' to show file name, city and class.",
    "Open the class folders in File Explorer to show where the PDFs ended up.",
]

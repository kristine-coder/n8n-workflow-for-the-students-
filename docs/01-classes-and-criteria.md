# Classes and criteria

## The six criteria

Every PDF is checked against six criteria. Each criterion gets a rating:

- **2** = clearly good for international students
- **1** = mixed or average
- **0** = clearly bad
- **N** = not mentioned in the text (counts as 0 points)

| Code | Criterion | 2 (good) | 1 (mixed) | 0 (bad) |
|---|---|---|---|---|
| A | Housing and living costs | Room up to 450 EUR/month and easy to find | 451-650 EUR, or cheap but long waiting lists | Above 650 EUR, or severe housing shortage |
| B | Visa and residence permit | Clear process, permit within about 6 weeks | Clear process, but 1-3 months or long waits for appointments | Unclear process, more than 3 months, or forms only in the local language |
| C | Language (English) | Many English programmes AND daily life/offices possible in English | English at university, but daily life/offices mostly in the local language | Few English programmes and little English in daily life |
| D | Public transport | Good network AND semester ticket or discount of at least 50% | Good network but small/no discount, or discount but unreliable service | Poor or irregular service and no discount |
| E | Safety | Described as safe | Mostly safe, with some problems (pickpocketing, unsafe areas at night) | Serious safety problems |
| F | Part-time jobs and university support | At least 20 hours/week allowed, jobs in English available, AND active international office | Only some of these | Work strongly restricted or no jobs, and little support |

## The five classes

The ratings are added up to a **total from 0 to 12**.

| Class label | Meaning | Rule | Points for city score |
|---|---|---|---|
| `very_student_friendly` | Very student-friendly | Total 10-12 | 3 |
| `partly_student_friendly` | Partly student-friendly | Total 7-9 | 2 |
| `hardly_student_friendly` | Hardly student-friendly | Total 4-6 | 1 |
| `not_student_friendly` | Not student-friendly | Total 0-3 | 0 |
| `insufficient_information` | The text does not contain enough facts | 3 or more criteria are N | not counted |

### Extra rules

1. **Insufficient information first:** if 3 or more criteria are N, the class is `insufficient_information`, whatever the total is.
2. **Knock-out rule:** if housing (A) or visa (B) is rated 0, the class can be at most `partly_student_friendly`. These are the two problems that can stop a student from coming at all.
3. **When in doubt, choose the lower rating.** This makes the model strict and predictable.
4. **Facts beat tone:** an enthusiastic or negative writing style must not change the rating. Only facts count.

### Does every case end up in a class?

Yes. Every total from 0 to 12 belongs to exactly one class, and texts with too few facts go to `insufficient_information`. If the model answers something unexpected, the workflow sends the file to a sixth folder, `needs_review`, so no file is lost.

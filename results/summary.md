# Results summary

**Agreement:** 13 of 14 PDFs (93%) got the expected class.

## Results per PDF

| File | City | Expected | Model | Match |
|---|---|---|---|---|
| athens_guide.pdf | Athens | hardly | hardly | yes |
| budapest_guide.pdf | Budapest | partly | partly | yes |
| dublin_guide.pdf | Dublin | partly | partly | yes |
| krakow_guide.pdf | Krakow | very | very | yes |
| leipzig_guide.pdf | Leipzig | very | very | yes |
| lisbon_blog.pdf | Lisbon | hardly | partly | no |
| lisbon_guide.pdf | Lisbon | partly | partly | yes |
| milan_guide.pdf | Milan | hardly | hardly | yes |
| munich_blog.pdf | Munich | very | very | yes |
| munich_guide.pdf | Munich | partly | partly | yes |
| northbridge_guide.pdf | Northbridge | insufficient | insufficient | yes |
| portvale_guide.pdf | Portvale | not | not | yes |
| vienna_guide.pdf | Vienna | very | very | yes |
| zurich_guide.pdf | Zurich | hardly | hardly | yes |

## Number of PDFs per class (model)

| Class | PDFs |
|---|---|
| very_student_friendly | 4 |
| partly_student_friendly | 5 |
| hardly_student_friendly | 3 |
| not_student_friendly | 1 |
| insufficient_information | 1 |
| needs_review | 0 |

## Confusion table (rows = expected, columns = model)

| expected \ model | very | partly | hardly | not | insufficient |
|---|---|---|---|---|---|
| very | 4 | 0 | 0 | 0 | 0 |
| partly | 0 | 4 | 0 | 0 | 0 |
| hardly | 0 | 1 | 3 | 0 | 0 |
| not | 0 | 0 | 0 | 1 | 0 |
| insufficient | 0 | 0 | 0 | 0 | 1 |

## City score (very=3, partly=2, hardly=1, not=0; average over the PDFs of a city)

| Rank | City | PDFs | Score |
|---|---|---|---|
| 1 | Krakow | 1 | 3.00 |
| 2 | Leipzig | 1 | 3.00 |
| 3 | Vienna | 1 | 3.00 |
| 4 | Munich | 2 | 2.50 |
| 5 | Budapest | 1 | 2.00 |
| 6 | Dublin | 1 | 2.00 |
| 7 | Lisbon | 2 | 2.00 |
| 8 | Athens | 1 | 1.00 |
| 9 | Milan | 1 | 1.00 |
| 10 | Zurich | 1 | 1.00 |
| 11 | Portvale | 1 | 0.00 |

## Wrong cases

- **lisbon_blog.pdf**: expected hardly_student_friendly, model said `A=0; B=0; C=2; D=2; E=1; F=0; TOTAL=5; CLASS=partly_student_friendly`

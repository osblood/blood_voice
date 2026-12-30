# Results

Written by `make compare` on 30 December 2026, on an Apple M5 Max. Do not change it by hand. How to read it: [How it is tested](04_how_it_is_tested.md).

## The words

| Language | Recordings | Same words | Same times | Wrong words, blood_voice | Wrong words, tinyasr as shipped |
| --- | --- | --- | --- | --- | --- |
| Dutch | 40 | 40 of 40 | 40 of 40 | 12.4% | 12.1% |
| English | 40 | 40 of 40 | 40 of 40 | 7.2% | 7.2% |
| Portuguese | 20 | 20 of 20 | 20 of 20 | 9.6% | 9.6% |
| Swedish | 10 | 10 of 10 | 10 of 10 | 17.5% | 17.5% |
| Danish | 10 | 10 of 10 | 10 of 10 | 15.7% | 15.7% |
| Norwegian | 10 | 10 of 10 | 10 of 10 | 7.6% | 7.6% |
| Icelandic | 10 | 10 of 10 | 10 of 10 | 11.0% | 11.0% |
| Afrikaans | 10 | 10 of 10 | 10 of 10 | 10.4% | 10.8% |
| **All** | 150 | **150 of 150** | **150 of 150** | 10.6% | 10.6% |

## The words, with the fast search (`--beam 1`)

| Language | Recordings | Same words | Same times | Wrong words, blood_voice | Wrong words, tinyasr as shipped |
| --- | --- | --- | --- | --- | --- |
| Dutch | 40 | 40 of 40 | 40 of 40 | 13.1% | 13.2% |
| English | 40 | 40 of 40 | 40 of 40 | 7.7% | 7.5% |
| Portuguese | 20 | 20 of 20 | 20 of 20 | 10.2% | 10.0% |
| Swedish | 10 | 10 of 10 | 10 of 10 | 18.4% | 18.4% |
| Danish | 10 | 10 of 10 | 10 of 10 | 15.7% | 15.1% |
| Norwegian | 10 | 10 of 10 | 10 of 10 | 7.6% | 7.6% |
| Icelandic | 10 | 10 of 10 | 10 of 10 | 13.2% | 12.8% |
| Afrikaans | 10 | 10 of 10 | 10 of 10 | 10.8% | 10.4% |
| **All** | 150 | **150 of 150** | **150 of 150** | 11.3% | 11.2% |

## One long recording

| Recording | Words | Same words | Same times | Wrong words as tinyasr | Wrong words with the safety net |
| --- | --- | --- | --- | --- | --- |
| Dutch, 6.6 minutes | 807 | yes | yes | 21.4% | 14.7% |
| English, 5.9 minutes | 810 | yes | yes | 7.2% | 7.2% |

## Names to expect

| Language | Same words | Same times | Names right without the list | with the list | Wrong words without the list | with the list |
| --- | --- | --- | --- | --- | --- | --- |
| Dutch | 40 of 40 | 40 of 40 | 96 of 120 | 111 of 120 | 12.4% | 10.2% |
| English | 40 of 40 | 40 of 40 | 113 of 120 | 114 of 120 | 7.2% | 6.9% |
| Portuguese | 20 of 20 | 20 of 20 | 56 of 60 | 56 of 60 | 9.6% | 9.6% |

## Finding out the language

| What it hears | Same answer | Right | More than 50% sure | Right when it is that sure |
| --- | --- | --- | --- | --- |
| The first 2 s | 100 of 100 | 87.0% | 59.0% | 100.0% |
| The first 4 s | 100 of 100 | 95.0% | 87.0% | 100.0% |
| The first 6 s | 100 of 100 | 99.0% | 96.0% | 100.0% |
| All of it | 100 of 100 | 100.0% | 99.0% | 100.0% |

## Paragraphs

| Text | Words | Paragraphs | Same places |
| --- | --- | --- | --- |
| English, a story | 197 | 4 | yes |
| Dutch, a story | 198 | 4 | yes |
| Dutch, loose sentences | 903 | 11 | yes |
| English, loose sentences | 812 | 11 | yes |
| Portuguese, loose sentences | 471 | 8 | yes |
| Swedish, loose sentences | 218 | 3 | yes |
| Danish, loose sentences | 169 | 2 | yes |
| Norwegian, loose sentences | 211 | 3 | yes |
| Icelandic, loose sentences | 215 | 4 | yes |
| Afrikaans, loose sentences | 220 | 3 | yes |

## Speed

Not measured yet.

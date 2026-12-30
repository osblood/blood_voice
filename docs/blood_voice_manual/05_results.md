# Results

Written by `make compare` on 30 December 2026, on an Apple M5 Max. Do not change it by hand. How to read it: [How it is tested](04_how_it_is_tested.md).

## The words

| Language | Recordings | Same words, floats | Same times, floats | Same words, 8 bits | Wrong words, blood_voice | Wrong words, tinyasr |
| --- | --- | --- | --- | --- | --- | --- |
| Dutch | 40 | 40 of 40 | 40 of 40 | 33 of 40 | 12.4% | 12.1% |
| English | 40 | 40 of 40 | 40 of 40 | 39 of 40 | 7.2% | 7.2% |
| Portuguese | 20 | 20 of 20 | 20 of 20 | 20 of 20 | 9.6% | 9.6% |
| Spanish | 20 | 20 of 20 | 20 of 20 | 17 of 20 | 5.8% | 6.0% |
| Italian | 20 | 20 of 20 | 20 of 20 | 16 of 20 | 18.6% | 18.6% |
| Swedish | 10 | 10 of 10 | 10 of 10 | 8 of 10 | 16.6% | 17.5% |
| Danish | 10 | 10 of 10 | 10 of 10 | 8 of 10 | 16.3% | 15.7% |
| Norwegian | 10 | 10 of 10 | 10 of 10 | 9 of 10 | 7.6% | 7.6% |
| Icelandic | 10 | 10 of 10 | 10 of 10 | 9 of 10 | 11.0% | 11.0% |
| Afrikaans | 10 | 10 of 10 | 10 of 10 | 10 of 10 | 10.8% | 10.8% |
| **All** | 190 | **190 of 190** | **190 of 190** | 169 of 190 | 11.1% | 11.1% |

## The words, with the fast search (`--beam 1`)

| Language | Recordings | Same words, floats | Same times, floats | Same words, 8 bits | Wrong words, blood_voice | Wrong words, tinyasr |
| --- | --- | --- | --- | --- | --- | --- |
| Dutch | 40 | 40 of 40 | 40 of 40 | 31 of 40 | 13.3% | 13.2% |
| English | 40 | 40 of 40 | 40 of 40 | 39 of 40 | 7.4% | 7.5% |
| Portuguese | 20 | 20 of 20 | 20 of 20 | 19 of 20 | 10.0% | 10.0% |
| Spanish | 20 | 20 of 20 | 20 of 20 | 19 of 20 | 5.4% | 5.4% |
| Italian | 20 | 20 of 20 | 20 of 20 | 17 of 20 | 19.7% | 20.0% |
| Swedish | 10 | 10 of 10 | 10 of 10 | 8 of 10 | 17.5% | 18.4% |
| Danish | 10 | 10 of 10 | 10 of 10 | 7 of 10 | 16.3% | 15.1% |
| Norwegian | 10 | 10 of 10 | 10 of 10 | 9 of 10 | 7.6% | 7.6% |
| Icelandic | 10 | 10 of 10 | 10 of 10 | 8 of 10 | 13.7% | 12.8% |
| Afrikaans | 10 | 10 of 10 | 10 of 10 | 9 of 10 | 10.8% | 10.4% |
| **All** | 190 | **190 of 190** | **190 of 190** | 166 of 190 | 11.7% | 11.6% |

## One long recording

| Recording | Words | Same words, floats | Same times, floats | Wrong words as tinyasr | Wrong words with the safety net |
| --- | --- | --- | --- | --- | --- |
| Dutch, 6.6 minutes | 807 | yes | yes | 21.8% | 15.0% |
| English, 5.9 minutes | 810 | yes | yes | 7.2% | 7.2% |

## Names to expect

| Language | Same words | Same times | Names right without the list | with the list | Wrong words without the list | with the list |
| --- | --- | --- | --- | --- | --- | --- |
| Dutch | 40 of 40 | 40 of 40 | 96 of 120 | 111 of 120 | 12.4% | 10.2% |
| English | 40 of 40 | 40 of 40 | 113 of 120 | 114 of 120 | 7.2% | 6.9% |
| Portuguese | 20 of 20 | 20 of 20 | 56 of 60 | 56 of 60 | 9.6% | 9.6% |
| Spanish | 20 of 20 | 20 of 20 | 54 of 60 | 54 of 60 | 6.6% | 6.6% |
| Italian | 20 of 20 | 20 of 20 | 42 of 60 | 42 of 60 | 18.7% | 18.7% |

## Finding out the language

| What it hears | Same answer | Right | More than 50% sure | Right when it is that sure |
| --- | --- | --- | --- | --- |
| The first 2 s | 140 of 140 | 84.3% | 61.4% | 97.7% |
| The first 4 s | 140 of 140 | 93.6% | 86.4% | 99.2% |
| The first 6 s | 140 of 140 | 98.6% | 93.6% | 100.0% |
| All of it | 140 of 140 | 99.3% | 96.4% | 100.0% |

## Paragraphs

| Text | Words | Paragraphs | Same places |
| --- | --- | --- | --- |
| English, a story | 197 | 4 | yes |
| Dutch, a story | 198 | 4 | yes |
| Dutch, loose sentences | 903 | 11 | yes |
| English, loose sentences | 812 | 11 | yes |
| Portuguese, loose sentences | 471 | 8 | yes |
| Spanish, loose sentences | 676 | 9 | yes |
| Italian, loose sentences | 680 | 8 | yes |
| Swedish, loose sentences | 218 | 3 | yes |
| Danish, loose sentences | 169 | 2 | yes |
| Norwegian, loose sentences | 211 | 3 | yes |
| Icelandic, loose sentences | 215 | 4 | yes |
| Afrikaans, loose sentences | 220 | 3 | yes |

## Speed

|  | blood_voice, all cores | tinyasr, 1 core | tinyasr, 6 cores |
| --- | --- | --- | --- |
| Dutch, 6.6 minutes | 4.5 s (89 times as fast as speech) | 8.8 s (45 times as fast as speech) | 3.5 s (115 times as fast as speech) |
| Loading the model for Dutch | 0.19 s | 0.07 s | 0.07 s |
| English, 5.9 minutes | 1.9 s (188 times as fast as speech) | 3.2 s (113 times as fast as speech) | 1.4 s (253 times as fast as speech) |
| Loading the model for English | 0.15 s | 0.06 s | 0.06 s |

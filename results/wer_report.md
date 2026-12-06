# WER report – Google FLEURS Hungarian (test, 100 utterances)

## Summary

| Model | WER | 95% CI | CER | Substitutions | Deletions | Insertions | Time (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| small | 38.5% | 35.1%–41.9% | 10.5% | 611 | 62 | 81 | 79.6 |
| large-v3 | 13.8% | 11.9%–15.7% | 4.2% | 213 | 13 | 44 | 261.3 |

## Paired comparison: small vs large-v3

- WER difference (small − large-v3): **24.7%**, 95% paired bootstrap CI 21.7%–27.7%.
- Share of bootstrap samples where large-v3 is not better: 0.0000.
- Per utterance: large-v3 better on 94, worse on 2, equal on 4 of 100.

## Per-utterance WER distribution

| Model | Median | 75th percentile | Max | Utterances with WER = 0 |
| --- | --- | --- | --- | --- |
| small | 38.1% | 50.0% | 92.9% | 1 |
| large-v3 | 12.7% | 19.3% | 50.0% | 16 |

## Hardest utterances (highest WER for small)

| # | Reference | small | large-v3 | WER small | WER large-v3 |
| --- | --- | --- | --- | --- | --- |
| 1 | a 403 as számú scotturb busz gyakran indul sintrába megállva cabo da roca nál | a nincs lesz hámas támóz kottur puszt gyakran indulsz én trába megállva kapotarokkánál | a 403 as számú scott turbusz gyakran indul szintrába megállva cabo de roca nál | 93% | 29% |
| 2 | martelly egy új kilenctagú ideiglenes választási tanács előtt cep tett esküt tegnap | ma terli egy új kiláztakunk teiglenes választásra tanács elő fep te te esküttek nap | marcelli egy új 9 szakon ideiglenes választási tanács elő cep tett esküdt tegnap | 92% | 42% |
| 3 | mindent figyelembe véve nem lenne meglepő ha őseink a fehérjeproblémát hasonlóképpen oldották volna meg mint a mai csimpánzok a szavannán | minden figyelembevéve nem lenne medd lepő ha ő seint a fehérje problémát hasonló tippen ordott tárt volna medd mint a mai csimpánzot a szavannál | minden figyelembe véve nem lenne meglepő ha őseink a fehérje problémát hasonló tippen oldották volna meg mint a mai simpánzok a szavannál | 80% | 35% |
| 4 | a mosasaurus volt a kora csúcsragadozója ezért nem félt semmitől kivéve egy másik mosasaurust | a mossosaurus volt akkora csúcsra kotózója azért tam felszámított kivéve egymásik mossosaurus t | a mosasaurus volt a kora csúcs ragadozója ezért nem fél semmitől kivéve egy másik mosasaurus t | 79% | 36% |
| 5 | a legtöbb kisebb sziget független nemzet vagy franciaországgal áll kapcsolatban és tengerparti luxusüdülőként híresek | a legtöbb kisztöbb sztiket függel a nemzet vagy franciószájkal elkapcsolatban egy tengárparti luxus időlőkén hígrasek | a legtöbb kisebb sziget függellen nemzet vagy franciaországgal áll kapcsolatban és tengerparti luxusütölőként híresek | 79% | 14% |
| 6 | az amerikai mérnöktestület becslése szerint 6 hüvelyknyi csapadék már megrepesztheti a korábban megsérült töltéseket | az amerikai mérnök testület pecsléshez szerint 6 hűvel is a csapaték már megrapazhatja korábban megsérül töltéseket | az amerikai mérnöktestület becslése szerint 6 hüvelyzni csapaték már megrapezheti a korábban megsérült töltéseket | 71% | 21% |
| 7 | a forró csokoládé teljesíti a belga elvárásokat a gyümölcslevek drágák de kiváló minőségűek | a forró cokolát egy teljesűnti a pelga elvárásokat a cümölcslevek trákára te kivel luminéuségűek | a forró csokoládét teljesíti a belga elvárásokat a gyümölcslevek trákák de kiváló menőségűek | 69% | 23% |
| 8 | a mau mozgalom által szervezett függetlenségi küzdelem során a városban egy békés összejövetelen megölték tupua tamasese lealofi iii nagyfőnököt | a maú mozgalom által szervezet függetlenségi küzdelem során a városban egy bék és összévetelen megölték tuppuat amassze le a ofi 3 nagy főnököt | a mau mozgalom által szervezett függetlenségi küzdelem során a városban egy békés összévetelen megölték tupua tamásze leofi iii nagyfőnököt | 68% | 16% |

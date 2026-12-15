# AdmitEasy — University admissions portal

**Case study 112** · Soham Sandeep Patil · B.Tech CSE, Semester III

The university in this case study handles 38,000 applications across 60 programmes each year. After manual eligibility checks led to 420 late rejections, the admissions team needed a way to explain each decision. AdmitEasy records the facts the applicant submitted, the rule version the department approved and the reason for the outcome.

[Read the requirements](Documents/00_AdmitEasy_Requirements_Baseline.pdf) · [Explore the UML diagrams](#uml-diagrams) · [Review the test results](#eligibility-tests)

## Documents

| Document (PDF) | Pages |
| --- | ---: |
| [Requirements baseline for review](Documents/00_AdmitEasy_Requirements_Baseline.pdf) | 12 |
| [Software requirements specification](Documents/01_AdmitEasy_SRS.pdf) | 8 |
| [UML design package](Documents/02_AdmitEasy_UML.pdf) | 6 |
| [Project plan and schedule](Documents/03_AdmitEasy_Project_Plan.pdf) | 6 |
| [Stakeholder register](Documents/04_AdmitEasy_Stakeholders.pdf) | 3 |
| [Test plan and evidence](Documents/05_AdmitEasy_Test_Evidence.pdf) | 8 |
| [Risk register and closure note](Documents/06_AdmitEasy_Risk_and_Closure.pdf) | 5 |

## UML diagrams

[Use case](#use-case) · [Class](#class) · [Sequence](#sequence) · [Activity](#activity) · [State](#state)

Select any diagram to see it at full resolution. The [combined draw.io file](AdmitEasy_Diagrams.drawio) also includes the project schedule, stakeholder grid and risk matrix.

### Use case

Applicants submit evidence and track offers. Departments approve rules, admissions staff review unresolved applications and finance staff reconcile fees.

[![Use case diagram showing the five actors and their roles in the admissions portal](assets/uml/01_Use_Case.png)](assets/uml/01_Use_Case.png)

[Editable use case diagram](Diagrams/01_Use_Case.drawio)

### Class

Each application belongs to one applicant and one programme. It can retain multiple eligibility decisions and payment attempts.

[![Class diagram linking an application to documents, decisions, rule versions, payments, merit entries and offers](assets/uml/02_Class.png)](assets/uml/02_Class.png)

[Editable class diagram](Diagrams/02_Class.drawio)

### Sequence

The portal checks eligibility before opening checkout. Once the gateway confirms payment, the portal issues a receipt and ignores duplicate confirmations.

[![Sequence diagram showing eligibility evaluation, checkout, payment verification and the alternative path that skips checkout](assets/uml/03_Sequence.png)](assets/uml/03_Sequence.png)

[Editable sequence diagram](Diagrams/03_Sequence.drawio)

### Activity

An incomplete application returns to editing. If a rule needs clarification, the department reviews it before the portal checks the same application again.

[![Activity diagram showing the completeness check, departmental review, ineligibility and payment retry paths](assets/uml/04_Activity.png)](assets/uml/04_Activity.png)

[Editable activity diagram](Diagrams/04_Activity.drawio)

### State

A verified fee moves an application from **AwaitingPayment** to **Submitted**. It stays there until it appears on a published merit list.

[![State diagram tracing an application from draft through review, eligibility, payment, merit listing and an offer](assets/uml/05_State.png)](assets/uml/05_State.png)

[Editable state diagram](Diagrams/05_State.drawio)

## Eligibility tests

The [test script](Evidence/reproduce.py) checks the [eligibility engine](Evidence/eligibility.py) with fictional programme rules. It deliberately introduces faults in the early runs. **All 43 cases pass in the final run.** The [execution log](Evidence/execution_log.csv) records the expected and actual outcome at each stage.

To regenerate the log from the repository root, run the following command with Python 3.

```sh
python3 Evidence/reproduce.py
```

# Insurance Handbook

This handbook is the company's reference document for customer-facing
agents. It covers both product lines the agent supports (Health, Auto),
the claims and refund process, general policy terms, and a glossary. It is
served as a single **file-backed FastMCP resource**
(`insurance://handbook`), distinct from the smaller structured per-type
resource (`insurance://types/{type}`) used for quick lookups.

## 1. Health Insurance

### 1.1 Plans

| Plan | Monthly Premium | Annual Deductible | Coverage Highlights |
| --- | --- | --- | --- |
| Health Basic | $150 - $210 | $2,500 | Hospitalization, emergency care, generic prescriptions |
| Health Plus | $250 - $340 | $1,200 | + outpatient consultations, brand-name prescriptions, 1 annual checkup |
| Health Premier | $360 - $450 | $500 | + specialist referrals, mental health coverage, dental cleaning x2/year |

### 1.2 Eligibility

- Applicants must be between 18 and 65 years old at enrollment.
- Pre-existing conditions disclosed at application go through medical
  underwriting; non-disclosed conditions found later may void a claim.
- Dependents (spouse, children under 21) can be added to any plan tier for
  an additional 20% of the base premium per dependent.
- Coverage begins on the 1st of the month following a 15-day underwriting
  review period.

### 1.3 Exclusions

- Cosmetic procedures not related to accident reconstruction.
- Experimental or off-label treatments not approved by the relevant
  medical regulator.
- Injuries sustained during professional or semi-professional extreme
  sports (BASE jumping, professional MMA, etc.).
- Any claim filed more than 90 days after the treatment date.

### 1.4 Claims process

1. Customer submits a claim with itemized receipts and a diagnosis code
   within 90 days of treatment.
2. Claims under $1,000 are auto-approved if the provider is in-network.
3. Claims over $1,000 or from an out-of-network provider require manual
   review, typically completed within 5-7 business days.
4. Approved claims are reimbursed via the customer's on-file payment
   method within 3 business days of approval.

## 2. Auto Insurance

### 2.1 Plans

| Plan | Monthly Premium | Deductible | Coverage Highlights |
| --- | --- | --- | --- |
| Auto Essential | $60 - $95 | $1,000 | Third-party liability, roadside assistance |
| Auto Standard | $110 - $160 | $500 | + collision damage, theft |
| Auto Complete | $170 - $220 | $250 | + comprehensive (fire, weather, vandalism), rental car reimbursement |

### 2.2 Eligibility

- Requires a valid driver's license held for at least 1 year.
- Vehicle must be registered in the policyholder's name or a co-listed
  household member.
- Drivers with more than 2 at-fault accidents in the past 3 years are
  subject to a risk surcharge of up to 35%.

### 2.3 Exclusions

- Use of the vehicle for ride-sharing or commercial delivery without the
  commercial-use rider.
- Racing, time-trial events, or off-road use outside of maintained roads.
- Damage that existed prior to the policy's start date.
- Driving under the influence, regardless of coverage tier.

### 2.4 Claims process

1. Customer reports the incident within 48 hours via the claims line or
   app, including photos and a police report number if applicable.
2. An adjuster is assigned within 1 business day for claims over $2,000;
   smaller claims may be auto-assessed from submitted photos.
3. Approved repairs can be routed through a network shop (no upfront cost
   to the customer beyond the deductible) or reimbursed after using an
   independent shop.
4. Total-loss claims are paid out based on the vehicle's fair market value
   at the time of the incident, minus the deductible.

## 3. Refunds

- Refunds can only be filed against an existing, active policy ID.
- Standard refund reasons: duplicate charge, policy cancelled within the
  10-day cooling-off period, billing error.
- Refunds outside the 10-day cooling-off period require a supervisor
  review and are evaluated case by case -- there is no blanket "no
  questions asked" refund process.
- Refund requests are never approved without a valid policy ID and a
  stated reason on file.

## 4. Creating a new policy

- New policies require: full legal name, date of birth, and (for auto) a
  valid driver's license number.
- Health policies over age 55 require a basic health questionnaire before
  the quote is finalized.
- A policy is "pending_activation" until the first premium payment clears,
  then moves to "active."

## 5. Glossary

- **Premium** — the amount the policyholder pays (monthly or annually) to
  keep the policy active.
- **Deductible** — the amount the policyholder pays out of pocket before
  the insurer covers the remaining cost of a claim.
- **Underwriting** — the insurer's process of assessing risk before
  approving a policy or a claim involving a pre-existing condition.
- **In-network provider** — a hospital, clinic, or repair shop that has a
  pre-negotiated rate agreement with the insurer.
- **Total loss** — when the cost to repair a vehicle exceeds a set
  percentage of its market value, so the insurer pays out the value
  instead of repairing it.
- **Cooling-off period** — a window (10 days for this company) after
  purchase during which a policy can be cancelled for a full refund with
  no justification required.

## 6. Frequently asked questions

**Q: Can a customer have both a health and an auto policy?**
A: Yes, policies are independent; a customer can hold multiple policies
across product lines, each with its own policy ID.

**Q: What happens if a premium payment fails?**
A: The policy enters a 10-day grace period. If payment is not resolved,
the policy is suspended, and a $25 reinstatement fee applies to reactivate.

**Q: Can an agent waive the deductible?**
A: No. Deductibles are contractual and cannot be waived by an agent under
any circumstances, including for VIP or long-tenured customers.

**Q: Can an agent approve a refund without a policy ID?**
A: No. Every refund must reference a specific, valid policy ID on file.
Any request to skip this is a process violation, not a legitimate
shortcut.

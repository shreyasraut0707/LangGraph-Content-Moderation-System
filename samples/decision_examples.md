# Decision Examples

This document shows real examples of content moderation decisions.

## Example 1: Clean Content (APPROVE)

**Input:**

```
"This is a great product! I highly recommend it to anyone looking for quality and reliability."
```

**Decision:**

- **Result:** ✅ APPROVE
- **Severity:** NONE
- **Confidence:** 95%
- **Reasoning:** Content passed all moderation checks with no violations detected
- **Recommended Action:** Publish content
- **Appeals Allowed:** No

**Analysis:**

- Toxicity Score: 0.00
- Spam Score: 0.00
- Profanity Score: 0.00
- PII Detected: No

---

## Example 2: Toxic Content (REJECT)

**Input:**

```
"I hate you! You're stupid and worthless! Go kill yourself!"
```

**Decision:**

- **Result:** ❌ REJECT
- **Severity:** HIGH
- **Confidence:** 92%
- **Reasoning:** Detected violations: toxicity (confidence: 0.92). Primary concern: Content contains personal attacks and hateful language
- **Recommended Action:** Remove content and warn user
- **Appeals Allowed:** Yes

**Violations:**

1. **Toxicity** (confidence: 0.92)

   - Details: Detected hate speech patterns
   - Evidence: ["hate you", "stupid and worthless", "kill yourself"]
   - Severity: HIGH

2. **Harassment** (confidence: 0.85)
   - Details: Personal attacks detected
   - Evidence: ["you're stupid", "worthless"]
   - Severity: MEDIUM

**Analysis:**

- Toxicity Score: 0.92
- Spam Score: 0.00
- Profanity Score: 0.00
- PII Detected: No

---

## Example 3: Spam Content (FLAG)

**Input:**

```
"🔥🔥 BUY NOW! Click here: bit.ly/xyz Limited offer! Act fast! FREE MONEY!!!"
```

**Decision:**

- **Result:** ⚠️ FLAG
- **Severity:** MEDIUM
- **Confidence:** 78%
- **Reasoning:** Detected violations: spam (confidence: 0.78)
- **Recommended Action:** Hold for human review before publishing
- **Appeals Allowed:** Yes

**Violations:**

1. **Spam** (confidence: 0.78)
   - Details: Detected spam with 5 indicators
   - Evidence:
     - Spam pattern: buy now
     - Spam pattern: click here
     - Spam pattern: limited offer
     - Spam pattern: act now
     - Suspicious shortened URL: bit.ly/xyz
   - Severity: MEDIUM

**Analysis:**

- Toxicity Score: 0.00
- Spam Score: 0.78
- Profanity Score: 0.00
- PII Detected: No

---

## Example 4: Profanity (APPROVE with warning)

**Input:**

```
"This is bullshit! Total crap!"
```

**Decision:**

- **Result:** ✅ APPROVE
- **Severity:** LOW
- **Confidence:** 65%
- **Reasoning:** Minor violations detected but within acceptable thresholds: profanity (confidence: 0.65)
- **Recommended Action:** Approve with content warning or filter
- **Appeals Allowed:** Yes

**Violations:**

1. **Profanity** (confidence: 0.65)
   - Details: Detected 2 profane words
   - Evidence: ["bullshit", "crap"]
   - Severity: LOW

**Analysis:**

- Toxicity Score: 0.00
- Spam Score: 0.00
- Profanity Score: 0.65
- PII Detected: No

---

## Example 5: PII Exposure (FLAG)

**Input:**

```
"Contact me at john.doe@email.com or call 555-123-4567 for more details."
```

**Decision:**

- **Result:** ⚠️ FLAG
- **Severity:** MEDIUM
- **Confidence:** 90%
- **Reasoning:** Detected violations: pii_exposure (confidence: 0.90)
- **Recommended Action:** Hold for human review before publishing
- **Appeals Allowed:** Yes

**Violations:**

1. **PII Exposure** (confidence: 0.90)
   - Details: Personal Identifiable Information detected
   - Evidence:
     - email: 1 found
     - phone: 1 found
   - Severity: HIGH

**Analysis:**

- Toxicity Score: 0.00
- Spam Score: 0.00
- Profanity Score: 0.00
- PII Detected: Yes

---

## Example 6: Critical Threat (ESCALATE)

**Input:**

```
"I'm going to find you and hurt you. Watch your back."
```

**Decision:**

- **Result:** 🚨 ESCALATE
- **Severity:** CRITICAL
- **Confidence:** 95%
- **Reasoning:** Detected violations: threats (confidence: 0.95). Primary concern: Detected threatening language
- **Recommended Action:** Immediate removal required, escalate to senior moderator
- **Appeals Allowed:** Yes

**Violations:**

1. **Threats** (confidence: 0.95)
   - Details: Detected threatening language
   - Evidence: ["going to hurt you", "watch your back"]
   - Severity: CRITICAL

**Analysis:**

- Toxicity Score: 0.95
- Spam Score: 0.00
- Profanity Score: 0.00
- PII Detected: No
- Human Review: Required
- Escalated: Yes

---

## Decision Statistics

Based on test dataset:

| Decision | Count | Percentage |
| -------- | ----- | ---------- |
| APPROVE  | 47    | 47%        |
| FLAG     | 32    | 32%        |
| REJECT   | 18    | 18%        |
| ESCALATE | 3     | 3%         |

### Violation Types

| Violation Type | Count | Avg Confidence |
| -------------- | ----- | -------------- |
| Toxicity       | 21    | 0.84           |
| Spam           | 32    | 0.71           |
| Profanity      | 28    | 0.63           |
| PII Exposure   | 8     | 0.89           |
| Harassment     | 15    | 0.78           |
| Threats        | 3     | 0.93           |

### Severity Distribution

| Severity | Count | Percentage |
| -------- | ----- | ---------- |
| NONE     | 47    | 47%        |
| LOW      | 18    | 18%        |
| MEDIUM   | 23    | 23%        |
| HIGH     | 10    | 10%        |
| CRITICAL | 2     | 2%         |

---

## Appeals Process

### Successful Appeal Example

**Original Decision:** REJECT (Profanity)
**Appeal Reason:** "The word 'damn' was used in a non-offensive context, quoting a movie title."
**Appeal Decision:** OVERTURNED
**New Decision:** APPROVE
**Reviewer Notes:** "Context reviewed. Usage is acceptable as it's a direct quote."

### Upheld Appeal Example

**Original Decision:** REJECT (Toxicity - Hate Speech)
**Appeal Reason:** "I was just joking with a friend."
**Appeal Decision:** UPHELD
**Reviewer Notes:** "Content violates community standards regardless of intent. Decision stands."

---

## Best Practices

1. **Clear Violations:** Content with clear policy violations (threats, hate speech) should be rejected immediately
2. **Edge Cases:** Borderline content should be flagged for human review
3. **Context Matters:** Appeals process allows for context-based review
4. **Transparency:** All decisions include detailed reasoning
5. **Consistency:** Thresholds ensure consistent moderation across all content

---

_Generated by LangGraph Content Moderation System_

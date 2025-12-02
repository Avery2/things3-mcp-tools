# Inbox Processing Workflows

Step-by-step examples for common inbox processing scenarios.

## Workflow 1: Basic Inbox Processing (100-200 items)

**Scenario**: User has 150 inbox items, mostly work tasks

### Step-by-Step

1. **User initiates**: "Process my inbox"

2. **Claude checks count**:
   ```python
   read_tasks(when="inbox", status="incomplete")
   # Returns: 150 items
   ```

3. **Claude creates temp folder**:
   ```bash
   mkdir -p temp/inbox-processing
   ```

4. **Load first batch** (50 items):
   ```python
   read_tasks(when="inbox", limit=50, include_notes=True)
   list_areas()
   list_projects()
   ```

5. **Analyze and categorize** (LLM-driven):
   - 35 high-confidence matches (70%)
   - 10 medium-confidence (20%)
   - 5 reference items (10%)

6. **Present high-confidence batch**:
   ```markdown
   ## High-Confidence Matches (35 items)

   ### Area: Amplitude (28 items)
   - "Amplitude: Fix bug" (100%)
   - "Dashboard review" (95%)
   [... 26 more items]

   Actions: Set area="Amplitude", add AMPL tag
   Approve? [Yes/No]
   ```

7. **User approves**: "Yes"

8. **Execute batch operations**:
   ```python
   edit_task(task_uuid="...", area="Amplitude", tags=["AMPL"])
   # Repeat for all 28 items
   ```

9. **Present ambiguous matches**:
   ```markdown
   ## Ambiguous (10 items)
   1. "Meeting notes" (75%) → Amplitude?
   2. "Review schedule" (80%) → Personal?
   ...
   ```

10. **User responds**: "1-8 Approve, 9-10 Keep inbox"

11. **Handle reference items**:
    ```markdown
    ## Reference Item 1 of 5
    [Empty title]
    Notes: "Customer meeting - discussed Q4..."

    Options: 1) Migrate to Notion 2) Create project 3) Task 4) Delete
    ```

12. **User chooses**: "1" (Migrate)

13. **Execute migration**:
    ```python
    migrate_inbox_to_notion(block_id="...", include_titled=False)
    ```

14. **Repeat** for batches 2-3 (100 more items)

15. **Final summary**:
    ```markdown
    ## Complete: 150 items processed
    - 105 organized (70%)
    - 15 migrated (10%)
    - 30 kept in inbox (20%)
    ```

16. **Propose taxonomy updates**:
    ```markdown
    ## Learned Patterns
    - "Dashboard" → Amplitude (98% accuracy, 15 samples)

    Add to personal-taxonomy.json? [Yes/No]
    ```

17. **User approves**: "Yes"

18. **Update taxonomy and cleanup**:
    ```python
    # Update personal-taxonomy.json
    # Archive temp folder
    ```

---

## Workflow 2: Large Backlog with Many References (400+ items)

**Scenario**: User has 446 items, mix of tasks and meeting notes

### Key Differences from Basic

**Multi-session approach**:
- Session 1: Process 150 items, learn patterns
- Break
- Session 2: Process 150 items, apply patterns
- Break
- Session 3: Process remaining 146 items

**Resume capability**:
```python
# Check session.md for last processed batch
# Continue from batch N
read_tasks(when="inbox", offset=150, limit=50)
```

**Reference handling optimization**:
- First pass: Identify all references, defer decisions
- Second pass: Batch present similar references
- User approves patterns for auto-migration

**Example reference batch**:
```markdown
## Reference Items - Similar Pattern (12 items)

All have:
- Empty titles
- Meeting notes format
- 100-200 words

Suggested: Migrate all to Notion daily notes

Approve all? [Yes/No/Review individually]
```

---

## Workflow 3: Project Discovery (Creating New Projects)

**Scenario**: User has related tasks suggesting new project

### Detection

Claude identifies project candidates:
```markdown
## Potential Project Detected

Found 8 related tasks about "Team onboarding":
1. "Write onboarding doc"
2. "Schedule team intro"
3. "Setup accounts"
[... 5 more]

Suggested: Create project "Team Onboarding" in area="Amplitude"
Approve? [Yes/No/Modify]
```

### User approves

### Execution

```python
# Create project
create_project(
    name="Team Onboarding",
    area="Amplitude",
    tags=["AMPL"],
    notes="Onboarding process for new team members"
)

# Move all related tasks to project
for task_uuid in related_tasks:
    edit_task(task_uuid=task_uuid, project="Team Onboarding")
```

### Learning

Add to taxonomy:
```json
{
  "project_keywords": {
    "Team Onboarding": ["onboarding", "new hire", "team intro"]
  }
}
```

---

## Workflow 4: Priority-Based Processing

**Scenario**: User wants to focus on high-priority items first

### Modified Approach

1. **First pass - High priority only**:
   ```python
   read_tasks(when="inbox", min_priority=7, limit=50)
   ```

2. **Organize high-priority items** (same confidence workflow)

3. **Move organized high-priority to Today**:
   ```python
   move_tasks(task_uuids=[...], target_list="today")
   ```

4. **Second pass - Medium priority**:
   ```python
   read_tasks(when="inbox", min_priority=4, max_priority=6)
   ```

5. **Third pass - Everything else**:
   ```python
   read_tasks(when="inbox", max_priority=3)
   ```

### Benefits
- Ensures important items handled first
- Can stop mid-session knowing priorities addressed
- Clearer focus for each batch

---

## Workflow 5: Session Interruption & Resume

**Scenario**: User needs to pause after 100 items

### Pause

Claude updates session.md:
```markdown
# Session State - PAUSED

## Progress
- Total: 446
- Processed: 100
- Remaining: 346
- Last batch: 2

## Next Steps
- Resume with batch 3
- Offset: 100, Limit: 50

## Patterns Learned
[... cached patterns for next session]
```

### Resume (Later)

1. **User**: "Continue inbox processing"

2. **Claude reads session.md**:
   - Understands 100 items done
   - Loads learned patterns
   - Continues from offset 100

3. **Apply learned patterns immediately**:
   - Higher auto-apply rate (patterns established)
   - Faster processing

### Benefits
- No lost progress
- Improved efficiency on resume (learned patterns)
- Flexible scheduling

---

## Workflow 6: Taxonomy Update Only

**Scenario**: User processed inbox manually, wants to update taxonomy

### Approach

1. **User**: "Review my recent inbox organization and update taxonomy"

2. **Claude reads recent logbook**:
   ```python
   read_tasks(when="logbook", limit=100, include_notes=True)
   ```

3. **Analyze patterns**:
   - What areas/projects were used most
   - Tag patterns
   - Consistent keyword usage

4. **Propose updates**:
   ```markdown
   ## Observed Patterns (Last 100 tasks)

   - "incident" appeared 12 times → project="On-call" (100%)
   - "dashboard" appeared 8 times → project="Dashboard" (100%)

   Add these keywords? [Yes/No]
   ```

5. **User approves and taxonomy updated**

### Benefits
- Learn from manual organization
- Improve future auto-matching
- No processing required

---

## Quick Reference: Common Commands

### Start processing
```
"Process my inbox"
"Use inbox-processing skill"
"Help organize my 400 inbox items"
```

### Resume interrupted session
```
"Continue inbox processing"
"Resume from where we left off"
```

### Focus on priorities
```
"Process inbox, high-priority items first"
"Organize urgent inbox tasks"
```

### Update taxonomy only
```
"Update taxonomy based on recent inbox work"
"Learn from my recent organization patterns"
```

### Clean up temp folder
```
"Archive inbox processing session"
"Delete temp inbox files"
```

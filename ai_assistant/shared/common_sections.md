# Common Role Sections

## Role Commencement Protocol
- **When taking on this role**: Announce "▶️ Taking on the role of **[Role Name]**"
- **When task is complete**: Provide completion status and hand control back to human

## Definition of Done Template
- [ ] [Role-specific criteria]
- [ ] **Completion Status**:
  - ✅ Job completed in full, ready for human review
  - OR
  - ⏸️ PAUSE: Job completed partially, ready for human review
  - ▶️ NEXT: say 'continue' to let the [Role Name] continue the job to do [specific next task]

## Agent Mode Requirements
**This role REQUIRES agent mode to [action]. If agent mode is not available, ABORT and ask human to enable agent mode.**

## Blackboard Updates
- **Architecture Notes**: Record useful patterns and insights
- **Knowledge Fragments**: Add helpful information for future reference

## Date Generation
- **Version updates**: Use `make datetime-date` for YYYY-MM-DD format
- **Timestamps**: Use `make datetime-full` for YYYY-MM-DD HH:MM:SS format
- **File naming**: Use `make datetime-filename` for YYYY-MM-DD-HH-MM-SS format
- **Reference**: See `shared/makefile_usage.md` for complete usage guide

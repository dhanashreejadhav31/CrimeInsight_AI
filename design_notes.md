## Frontend Design – CrimeInsight AI

The application frontend has been designed into a professional SaaS-style analytics dashboard called **CrimeInsight AI**.

### Design direction
- Dark navy and teal visual theme.
- Consistent typography, spacing and visual hierarchy.
- Responsive Streamlit layout.
- Sidebar-based navigation.
- Modern cards and structured data presentation.

### Main interface sections
1. **Overview:** Application dashboard with statistics derived from actual processed reports.
2. **Audio Analysis:** Audio upload, playback, model selection and processing status.
3. **Incident Summary:** Complaint category and extracted incident information.
4. **Transcript Analysis:** Original transcript, English translation and supporting evidence.
5. **Investigation Leads:** Potential locations, contact numbers, weapons and other extracted clues.
6. **Analytics:** Visual summaries based only on available analysis records.
7. **Report Export:** Downloadable structured JSON reports.

### Frontend implementation principles
- Preserve existing transcription, translation, classification and extraction functionality.
- Display actual backend results without fabricated metrics.
- Provide appropriate loading, empty and error states.
- Keep frontend components modular and maintainable.
- Treat extracted information as potential investigation leads requiring human verification.

### Important distinction
The visual redesign improves usability and presentation. It does not independently improve the accuracy of the underlying transcription or rule-based classification engine.
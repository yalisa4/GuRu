import marimo

__generated_with = "0.14.17"
app = marimo.App()


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    return mo, pd


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        """
    # GuRu filename standardisation
    ## 1. Import Excel files
    Combine the existing wave proposals with the previous filename corrections.
    No source files are renamed.
    """
    )
    return


@app.cell
def _(mo):
    wave_path = mo.ui.text(value="Report_DatawikiFiles_wave_proposals (3).xlsx", label="Wave proposals", full_width=True)
    corrected_path = mo.ui.text(value="Report_DatawikiFiles_corrected.xlsx", label="Previous corrections", full_width=True)
    mo.vstack([wave_path, corrected_path])
    return corrected_path, wave_path


@app.cell
def _(pd, wave_path):
    wave_df = pd.read_excel(wave_path.value, sheet_name="File names", dtype=str, keep_default_na=False)
    wave_df
    return (wave_df,)


@app.cell
def _(corrected_path, pd):
    corrected_df = pd.read_excel(corrected_path.value, sheet_name="File names", dtype=str, keep_default_na=False)
    corrected_df
    return (corrected_df,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""## 2. Prepare and combine datasets""")
    return


@app.cell
def _(corrected_df, wave_df):
    # Keep both sets of proposals and notes under distinct column names.
    wave_prepared = wave_df.rename(columns={
        "file_name_proposal": "wave_proposal",
        "status": "wave_status",
        "notes": "wave_notes"
    })
    corrected_prepared = corrected_df.rename(columns={
        "file_name_proposal": "previous_proposal",
        "notes": "previous_notes"
    })
    return corrected_prepared, wave_prepared


@app.cell
def _(corrected_prepared, wave_prepared):
    # Preserve all historical rows and any unmatched filenames from either input.
    combined_df = corrected_prepared.merge(
        wave_prepared,
        on="file_name",
        how="outer",
        validate="many_to_one",
        indicator=True
    )
    combined_df
    return (combined_df,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""## 3. Validate the merge""")
    return


@app.cell
def _(combined_df, corrected_df, wave_df):
    print("Wave rows:", len(wave_df))
    print("Corrected rows:", len(corrected_df))
    print("Combined rows:", len(combined_df))
    print("Unique filenames:", combined_df["file_name"].nunique())
    combined_df["_merge"].value_counts()
    return


@app.cell
def _(combined_df, mo):
    mo.ui.table(combined_df)
    return


@app.cell
def _(combined_df, mo):
    mo.md("### Unmatched rows")
    mo.ui.table(combined_df.loc[combined_df["_merge"] != "both"])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        """
    ## 4. Standardise subject and content
    Use the previous corrections as proposals, not as approved names.
    Keep the original values and flag unresolved cases. Wave and date are not changed here.
    """
    )
    return


@app.cell
def _(combined_df, pd):
    # Split the current filename only if it has exactly four non-empty parts.
    subject_content_df = combined_df.copy()
    _parts = subject_content_df["file_name"].str.split("_")
    _valid = _parts.map(lambda p: isinstance(p, list) and len(p) == 4 and all(x.strip() for x in p))
    subject_content_df["subject_old"] = _parts.str[0].where(_valid, "")
    subject_content_df["content_old"] = _parts.str[1].where(_valid, "")
    # Preserve the historical corrections, including competing proposals.
    subject_content_df["subject_new"] = subject_content_df["subject"].fillna("").str.strip()
    subject_content_df["content_new"] = subject_content_df["content"].fillna("").str.strip()
    # The HTML lists Child, Mother, Partner and Family; Fetal is tentative.
    _allowed = {"Child", "Mother", "Partner", "Family"}
    for _field in ["subject", "content"]:
        _old = subject_content_df[f"{_field}_old"]
        _new = subject_content_df[f"{_field}_new"]
        _status = pd.Series("unchanged", index=subject_content_df.index)
        _status.loc[_old.ne(_new)] = "changed"
        _status.loc[_new.eq("") | _new.str.contains(r"\s|_", regex=True)] = "to_check"
        if _field == "subject":
            _status.loc[~_new.isin(_allowed)] = "to_check"
        else:
            # Questionnaire section codes are not descriptive content names.
            _status.loc[_new.str.fullmatch(r"[A-Z](?:[0-9-]*)")] = "to_check"
        _status.loc[~_valid | subject_content_df["_merge"].ne("both")] = "to_check"
        subject_content_df[f"{_field}_status"] = _status
    # Notes remain untouched; their interpretation belongs to a later step.
    subject_content_df["notes_pending"] = subject_content_df["previous_notes"].fillna("").str.strip().ne("")
    return (subject_content_df,)


@app.cell
def _(mo, pd, subject_content_df):
    subject_content_summary = pd.concat([
        subject_content_df["subject_status"].value_counts().rename("subject"),
        subject_content_df["content_status"].value_counts().rename("content")
    ], axis=1).fillna(0).astype(int)
    mo.ui.table(subject_content_summary.reset_index().rename(columns={"index": "status"}))
    return


@app.cell
def _(mo, subject_content_df):
    _columns = ["old_file_name", "file_name", "previous_proposal", "subject_old", "subject_new", "subject_status", "content_old", "content_new", "content_status", "previous_notes"]
    _review = subject_content_df["subject_status"].eq("to_check") | subject_content_df["content_status"].eq("to_check")
    _changed = subject_content_df["subject_status"].eq("changed") | subject_content_df["content_status"].eq("changed")
    mo.ui.tabs({
        "All proposals": mo.ui.table(subject_content_df[_columns]),
        "Changed": mo.ui.table(subject_content_df.loc[_changed, _columns]),
        "To check": mo.ui.table(subject_content_df.loc[_review, _columns]),
        "Notes pending": mo.ui.table(subject_content_df.loc[subject_content_df["notes_pending"], _columns])
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        """
    ## 5. Standardise wave and questionnaire sections
    Recheck the wave with the corrected subject and content. Keep the earlier wave proposal for comparison.
    Extract questionnaire sections from the previous source column; omit question numbers.
    Uncertain results are flagged, not guessed.
    """
    )
    return


@app.cell
def _(mo):
    lookup_path = mo.ui.text(value="wave_lookup.xlsx", label="Wave lookup Excel", full_width=True)
    lookup_path
    return (lookup_path,)


@app.cell
def _(lookup_path, pd):
    wave_lookup = pd.read_excel(lookup_path.value, dtype=str, keep_default_na=False)
    wave_lookup.columns = wave_lookup.columns.str.strip().str.casefold()
    wave_lookup = wave_lookup.fillna("")
    for _column in ["subject", "content"]:
        if _column not in wave_lookup:
            wave_lookup[_column] = ""
    for _column in ["current_wave_code", "wave_name_new", "subject", "content"]:
        wave_lookup[_column] = wave_lookup[_column].str.replace(r"\s+", "", regex=True)
    wave_lookup
    return (wave_lookup,)


@app.cell
def _():
    import re

    def find_wave(lookup, key, subject, content):
        # Full filename and wave keys are matched exactly, ignoring case and whitespace.
        key = "".join(key.split()).casefold()
        subject = "".join(subject.split()).casefold()
        content = "".join(content.split()).casefold()
        matches = lookup.loc[lookup.current_wave_code.str.casefold().eq(key)].copy()
        matches = matches.loc[matches.subject.map(lambda x: not x or x.casefold() == subject)]
        matches = matches.loc[matches.content.map(lambda x: not x or x.casefold() in content)]
        if matches.empty:
            return set()
        priority = 2 * matches.content.ne("").astype(int) + matches.subject.ne("").astype(int)
        return set(matches.loc[priority.eq(priority.max()), "wave_name_new"])

    def extract_section(source):
        # Only parse explicitly labelled GR questionnaire sections.
        match = re.fullmatch(r"(GR\d+)\.([A-Z](?:[0-9,-]*))", source)
        if match:
            return match.group(2)[0], "extracted"
        if re.match(r"GR\d+\.", source):
            return "", "to_check"
        return "", "not_applicable"

    def standardise_wave(row, lookup):
        parts = row["file_name"].split("_")
        source = str(row.get("source", "")).strip()
        section, section_status = extract_section(source)
        result = dict(wave_base="", section=section, section_status=section_status,
                      wave_final="", wave_final_status="to_check", wave_review_notes="",
                      date_current="", file_name_proposal="")
        if len(parts) != 4 or not all(p.strip() for p in parts):
            result["wave_review_notes"] = "Invalid current filename structure."
            return result
        old_subject, old_content, old_wave, date = parts
        result["date_current"] = date
        subject, content = row["subject_new"], row["content_new"]
        previous = row.get("wave_new", "")
        # Re-evaluate only with explicit rules; do not infer measurement source from age.
        targets = find_wave(lookup, row["file_name"], subject, content)
        if not targets:
            targets = find_wave(lookup, old_wave, subject, content)
        # A previous proposal may be retained when the lookup has no new rule,
        # but changed subject/content requires review in that case.
        reason = []
        if len(targets) > 1:
            reason.append("Conflicting lookup targets: " + ", ".join(sorted(targets)))
            target = ""
        elif targets:
            target = next(iter(targets))
            if previous and target != previous:
                reason.append("Wave differs from previous proposal; verify.")
        elif previous and row.get("wave_status") in {"changed", "already_standard"}:
            target = previous
            if subject != old_subject or content != old_content:
                reason.append("Earlier wave retained; recheck after subject/content change.")
        else:
            target = ""
            reason.append("No confirmed wave mapping.")
        # A change in the previous source may imply a different measurement or age.
        source_base = source.split(".", 1)[0] if source.startswith("GR") else source
        if source_base and source_base.casefold() != old_wave.casefold():
            reason.append("Previous source differs from current wave: " + source)
        if "sleep" in old_content.casefold() and old_wave == "9-13Y":
            reason.append("Sleep study: confirm recording versus questionnaire.")
        if not target or "_" in target:
            reason.append("Missing or invalid wave target.")
            target = ""
        if section_status == "to_check":
            reason.append("Complex questionnaire section; verify manually.")
        if section and target and not target.startswith("qu") and "-qu" not in target:
            reason.append("Section found for a non-questionnaire wave.")
            section_status = "to_check"
        final = target + "-" + section if target and section and section_status == "extracted" and not target.endswith("-" + section) else target
        result.update(wave_base=target, wave_final=final, section_status=section_status,
                      wave_final_status="to_check" if reason else ("changed" if final != old_wave else "unchanged"),
                      wave_review_notes="; ".join(reason))
        if final and subject and content and "_" not in subject + content and section_status != "to_check":
            result["file_name_proposal"] = "_".join([subject, content, final, date])
        return result

    return (standardise_wave,)


@app.cell
def _(pd, standardise_wave, subject_content_df, wave_lookup):
    _results = pd.DataFrame([standardise_wave(row, wave_lookup) for row in subject_content_df.to_dict("records")], index=subject_content_df.index)
    full_proposals = pd.concat([subject_content_df, _results], axis=1)
    # Repeated historical rows alone are not a collision; distinct current names are.
    _counts = full_proposals.loc[full_proposals.file_name_proposal.ne("")].groupby("file_name_proposal").file_name.nunique()
    full_proposals["name_collision"] = full_proposals.file_name_proposal.isin(_counts[_counts.gt(1)].index)
    full_proposals["multiple_proposals"] = full_proposals.groupby("file_name").file_name_proposal.transform("nunique").gt(1)
    full_proposals["review_required"] = full_proposals[["subject_status", "content_status", "wave_final_status", "section_status"]].eq("to_check").any(axis=1) | full_proposals.name_collision | full_proposals.multiple_proposals | full_proposals.notes_pending | full_proposals.file_name_proposal.eq("")
    return (full_proposals,)


@app.cell
def _(full_proposals, mo):
    _columns = ["old_file_name", "file_name", "previous_proposal", "file_name_proposal", "wave_old", "wave_new", "wave_base", "section", "wave_final", "wave_final_status", "wave_review_notes", "previous_notes", "review_required"]
    mo.vstack([mo.md(f"**{len(full_proposals)} rows retained**"), mo.ui.tabs({
        "Wave summary": mo.ui.table(full_proposals.wave_final_status.value_counts().rename_axis("status").reset_index(name="count")),
        "All proposals": mo.ui.table(full_proposals[_columns]),
        "Sections": mo.ui.table(full_proposals.loc[full_proposals.section.ne(""), _columns]),
        "To check": mo.ui.table(full_proposals.loc[full_proposals.review_required, _columns])
    })])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        """
    ## 6. Interpret previous notes and propose actions
    Original notes are preserved. Actions are suggestions only, never executed.
    Questions, mixed instructions and uncertain cases remain under review.
    """
    )
    return


@app.cell
def _():
    import re as note_re

    def interpret_note(note):
        text = str(note or "").strip().casefold()
        if not text:
            return "", "no_note", "", ""
        # Identify topics independently, so mixed notes retain all signals.
        patterns = {
            "remove": r"\b(?:remov\w*|delet\w*|do not use)\b",
            "merge": r"\b(?:combin\w*|recombin\w*|merg\w*)\b",
            "split": r"\b(?:separat\w*|separte|split)\b",
            "duplicate": r"\b(?:duplicat\w*|repetitions)\b",
            "naming": r"\b(?:naming|rename|call it|consistency|better name)\b",
            "source_or_age": r"\b(?:source|souce|age|ages|timing|timepoint|time points|median weeks|time seems)\b",
            "missing_data": r"\b(?:missing|not all info|not included|not complete|data loss)\b",
            "data_quality": r"\b(?:wrong|incorrect|error|repetitions|data loss)\b",
            "abbreviation": r"\b(?:abbreviations?|reference)\b",
            "consult_pi": r"\bpi\b",
            "subject": r"\b(?:subject|about the mother|about the child)\b",
        }
        tags = [key for key, pattern in patterns.items() if note_re.search(pattern, text)]
        # Only promote unambiguous instructions to an explicit action proposal.
        uncertain = "?" in text or bool(note_re.search(r"\b(?:check|discuss|possibly|could|unclear|or|todo|not sure|i think)\b", text))
        action = "review"
        if not uncertain:
            if note_re.fullmatch(r"(?:duplicate(?: info(?: in .+)?| of .+)?|typo),\s*remove[.!]?|do not use this,\s*remove[.!]?", text):
                action = "remove"
            elif note_re.fullmatch(r"keep these separate \(as they were before\)", text):
                action = "keep_separate"
            elif note_re.match(r"recombine:", text):
                action = "merge"
            elif note_re.match(r"this is a \"general\" file, split into", text):
                action = "split"
        # Tentative suggestions remain review, but candidate actions are visible.
        suggestions = [x for x in ("remove", "merge", "split") if x in tags]
        if "keep" in text and "split" in suggestions:
            suggestions[suggestions.index("split")] = "keep_separate"
        return action, "to_check", "; ".join(tags) or "other", "; ".join(suggestions)

    return (interpret_note,)


@app.cell
def _(full_proposals, interpret_note, pd):
    action_df = full_proposals.copy()
    _notes = action_df.previous_notes.fillna("")
    _classified = pd.DataFrame([interpret_note(n) for n in _notes], index=action_df.index,
                               columns=["action", "notes_status", "note_topics", "suggested_actions"])
    action_df = pd.concat([action_df, _classified], axis=1)
    _no_note = action_df.action.eq("")
    action_df.loc[_no_note, "action"] = "rename"
    action_df.loc[_no_note & action_df.review_required, "action"] = "review"
    action_df.loc[_no_note & ~action_df.review_required & action_df.file_name_proposal.eq(action_df.file_name), "action"] = "keep"
    action_df["review_required"] = action_df.review_required | action_df.notes_status.eq("to_check") | action_df.action.isin(["remove", "merge", "split", "keep_separate", "review"])
    # A proposal is not an approval, even when the action is explicit.
    action_df["approval_status"] = "pending"
    action_df["reviewer_notes"] = ""
    return (action_df,)


@app.cell
def _(action_df, mo):
    _columns = ["old_file_name", "file_name", "file_name_proposal", "previous_notes", "action", "suggested_actions", "note_topics", "notes_status", "review_required"]
    mo.vstack([mo.md("### Notes and proposed actions"), mo.ui.tabs({
        "Action summary": mo.ui.table(action_df.action.value_counts().rename_axis("action").reset_index(name="count")),
        "All rows": mo.ui.table(action_df[_columns]),
        "Previous notes": mo.ui.table(action_df.loc[action_df.notes_status.eq("to_check"), _columns]),
        "Structural actions": mo.ui.table(action_df.loc[action_df.action.isin(["remove", "merge", "split", "keep_separate"]), _columns]),
        "Manual review": mo.ui.table(action_df.loc[action_df.review_required, _columns])
    })])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""## 7. Additional filename proposals\nOnly the proposed name is added. Original notes and Python proposals are preserved. All additional proposals require review.""")
    return


@app.cell
def _(mo):
    llm_path = mo.ui.text(value="llm_filename_review.csv", label="Additional filename proposals", full_width=True)
    llm_path
    return (llm_path,)


@app.cell
def _(action_df, llm_path, pd):
    _keys = ["old_file_name", "file_name", "previous_proposal", "previous_notes"]
    _review = pd.read_csv(llm_path.value, dtype=str, keep_default_na=False)
    _review = _review[_keys + ["llm_filename_proposal"]].drop_duplicates()
    if _review.duplicated(_keys).any():
        raise ValueError("Conflicting filename proposals for identical source records.")
    editorial_df = action_df.merge(_review, on=_keys, how="left", validate="many_to_one", indicator="_proposal_match")
    editorial_df["llm_filename_proposal"] = editorial_df.llm_filename_proposal.fillna("")
    editorial_df["review_required"] = editorial_df.review_required | editorial_df.llm_filename_proposal.ne("") | editorial_df._proposal_match.ne("both")
    editorial_df = editorial_df.drop(columns="_proposal_match")
    assert len(editorial_df) == len(action_df)
    return (editorial_df,)


@app.cell
def _(editorial_df, mo):
    _cols = ["old_file_name", "file_name", "previous_proposal", "file_name_proposal", "llm_filename_proposal", "previous_notes", "action", "review_required"]
    mo.ui.tabs({
        "All rows": mo.ui.table(editorial_df[_cols]),
        "Additional proposals": mo.ui.table(editorial_df.loc[editorial_df.llm_filename_proposal.ne(""), _cols]),
        "Manual review": mo.ui.table(editorial_df.loc[editorial_df.review_required, _cols])
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        """
    ## 8. Final validation
    Compare both proposals without automatically approving either. All original rows and notes are retained.
    A valid filename structure does not establish that its research content is correct.
    """
    )
    return


@app.cell
def _(corrected_df, editorial_df, pd, wave_df):
    import re as validation_re
    from datetime import datetime

    def valid_name(name):
        parts = str(name).split("_")
        if len(parts) != 4 or any(not p or validation_re.search(r"[\s\[\]<>]", p) for p in parts):
            return False
        if parts[0] not in {"Child", "Mother", "Partner", "Family"}:
            return False
        if not validation_re.fullmatch(r"[0-9]{8}", parts[3]):
            return False
        try:
            datetime.strptime(parts[3], "%Y%m%d")
        except ValueError:
            return False
        return True

    final_df = editorial_df.copy()
    _python = final_df.file_name_proposal.fillna("")
    _llm = final_df.llm_filename_proposal.fillna("")
    _checks = []
    for _series in [_python, _llm]:
        _valid = _series.map(valid_name)
        _counts = final_df.loc[_valid].groupby(_series[_valid]).file_name.nunique()
        _checks.append((_valid, _series.isin(_counts[_counts.gt(1)].index)))
    _python_valid, _python_collision = _checks[0]
    _llm_valid, _llm_collision = _checks[1]
    # Detect collisions across the two alternative proposal columns as well.
    _names = pd.concat([pd.DataFrame({"file_name": final_df.file_name, "proposal": _python}) ,
                        pd.DataFrame({"file_name": final_df.file_name, "proposal": _llm})])
    _names = _names.loc[_names.proposal.map(valid_name)]
    _cross = _names.groupby("proposal").file_name.nunique()
    _cross_collision = _python.isin(_cross[_cross.gt(1)].index) | _llm.isin(_cross[_cross.gt(1)].index)
    _current_dates = final_df.file_name.str.split("_").str[-1]
    _date_changed = (_python.ne("") & _python.str.split("_").str[-1].ne(_current_dates)) | (_llm.ne("") & _llm.str.split("_").str[-1].ne(_current_dates))
    final_df["review_required"] = final_df.review_required | ~_python_valid | (_llm.ne("") & ~_llm_valid) | _python_collision | _llm_collision | _cross_collision | _date_changed
    _metrics = {
        "Rows retained": len(final_df),
        "Unique current filenames": final_df.file_name.nunique(),
        "Missing current filenames": len(set(wave_df.file_name) - set(final_df.file_name)),
        "Unmatched rows": int(final_df._merge.ne("both").sum()),
        "Python proposals": int(_python.ne("").sum()),
        "Python proposals passing structural checks": int(_python_valid.sum()),
        "LLM proposals": int(_llm.ne("").sum()),
        "LLM proposals failing structural checks": int((_llm.ne("") & ~_llm_valid).sum()),
        "Rows with proposal collisions": int(_cross_collision.sum()),
        "Rows with changed proposal date": int(_date_changed.sum()),
        "Rows requiring review": int(final_df.review_required.sum()),
    }
    validation_summary = pd.DataFrame(_metrics.items(), columns=["Check", "Count"])
    # Verify original row identities and notes, including repeated records.
    _keys = ["old_file_name", "file_name", "previous_proposal", "previous_notes"]
    _expected = corrected_df.rename(columns={"file_name_proposal": "previous_proposal", "notes": "previous_notes"})
    _expected_counts = _expected[_keys].fillna("").value_counts()
    _actual_counts = final_df[_keys].fillna("").value_counts()
    assert _actual_counts.reindex(_expected_counts.index, fill_value=0).ge(_expected_counts).all(), "Original records or notes lost"
    assert not (set(wave_df.file_name) - set(final_df.file_name)), "Current filenames lost"
    return final_df, validation_summary


@app.cell
def _(final_df):
    # Keep technical columns internally; expose only the agreed output columns.
    export_df = final_df[[
        "old_file_name", "file_name", "previous_proposal", "file_name_proposal",
        "llm_filename_proposal", "subject_new", "content_new", "wave_old",
        "wave_final", "wave_final_status", "date_current", "previous_notes", "action"
    ]].copy().rename(columns={
        "subject_new": "subject", "content_new": "content",
        "wave_final": "wave_new", "wave_final_status": "wave_status",
        "date_current": "date"
    })
    def review_message(row):
        messages = []
        for field in ["subject_status", "content_status", "section_status"]:
            if row[field] == "to_check":
                messages.append(field.replace("_status", "") + " to check")
        if row["wave_review_notes"]:
            messages.append(str(row["wave_review_notes"]))
        if row["wave_final_status"] == "to_check" and not row["wave_review_notes"]:
            messages.append("Wave to check")
        if row["name_collision"]:
            messages.append("Possible duplicate proposed name")
        if row["multiple_proposals"]:
            messages.append("Multiple proposals for current filename")
        if not row["file_name_proposal"]:
            messages.append("Incomplete Python proposal")
        if row["llm_filename_proposal"]:
            messages.append("Additional proposal requires approval")
        if row["previous_notes"]:
            messages.append("See previous notes")
        if row["review_required"]:
            messages.append("Manual review required")
        return "; ".join(dict.fromkeys(messages))
    export_df["review_notes"] = final_df.apply(review_message, axis=1)
    export_review = export_df.loc[final_df.review_required].copy()
    return export_df, export_review


@app.cell
def _(export_df, export_review, mo, validation_summary):
    mo.ui.tabs({
        "Validation summary": mo.ui.table(validation_summary),
        "All proposals": mo.ui.table(export_df),
        "Manual review": mo.ui.table(export_review),
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""## 9. Export Excel\nDownload the 14 selected columns, a filtered review sheet and the validation summary. Proposals are not approved filenames.""")
    return


@app.cell
def _(export_df, export_review, mo, pd, validation_summary):
    import io as export_io
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    _buffer = export_io.BytesIO()
    with pd.ExcelWriter(_buffer, engine="openpyxl") as _writer:
        for _name, _table in [("File names", export_df), ("Manual review", export_review), ("Summary", validation_summary)]:
            _table.to_excel(_writer, sheet_name=_name, index=False)
            _sheet = _writer.sheets[_name]
            _sheet.freeze_panes = "C2" if _name != "Summary" else "A2"
            _sheet.auto_filter.ref = _sheet.dimensions
            for _cell in _sheet[1]:
                _cell.font = Font(bold=True, color="FFFFFF")
                _cell.fill = PatternFill("solid", fgColor="24455F")
                _cell.alignment = Alignment(wrap_text=True, vertical="center")
            _sheet.row_dimensions[1].height = 30
            for _i, _column in enumerate(_table.columns, 1):
                _width = min(58, max(16, len(_column) + 2, int(_table[_column].astype(str).str.len().quantile(.90)) + 2 if len(_table) else 16))
                _sheet.column_dimensions[get_column_letter(_i)].width = _width
            # Export source text literally, not as spreadsheet formulas.
            for _row in _sheet.iter_rows(min_row=2):
                for _cell in _row:
                    if _cell.data_type == "f":
                        _cell.data_type = "s"
    mo.download(data=_buffer.getvalue(), filename="Report_DatawikiFiles_final_proposals.xlsx", label="Download final Excel proposals")
    return


if __name__ == "__main__":
    app.run()

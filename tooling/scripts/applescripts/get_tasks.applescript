-- Get tasks from Things3 as JSON Lines (one JSON object per line)
-- Supports built-in lists: Inbox, Today, Anytime, Upcoming, Someday, Logbook, Trash
-- Also supports accessing tasks from projects and areas directly
-- Usage: osascript get_tasks.applescript "Inbox"

on run argv
	set listName to item 1 of argv

	tell application "Things3"
		set taskList to to dos of list listName

		repeat with aTodo in taskList
			try
				-- Get basic fields
				set taskId to id of aTodo
				set taskTitle to my escapeJSON(name of aTodo)
				set taskNotes to my escapeJSON(notes of aTodo)
				set taskStatus to (status of aTodo) as text

				-- Get dates (using as text consistently)
				set taskCreated to (creation date of aTodo) as text
				set taskModified to (modification date of aTodo) as text

				set taskStart to ""
				try
					set taskStart to (start date of aTodo) as text
				end try

				set taskDeadline to ""
				try
					set taskDeadline to (due date of aTodo) as text
				end try

				set taskStartType to ""
				try
					set taskStartType to (start of aTodo) as text
				end try

				-- Get area
				set taskArea to ""
				try
					set areaObj to area of aTodo
					if areaObj is not missing value then
						set taskArea to my escapeJSON(name of areaObj)
					end if
				end try

				-- Get project
				set taskProject to ""
				try
					set projectObj to project of aTodo
					if projectObj is not missing value then
						set taskProject to my escapeJSON(name of projectObj)
					end if
				end try

				-- Get tags as comma-separated string
				set taskTags to ""
				try
					set taskTagsList to tag names of aTodo
					if (count of taskTagsList) > 0 then
						set oldDelims to AppleScript's text item delimiters
						set AppleScript's text item delimiters to ","
						set taskTags to taskTagsList as text
						set AppleScript's text item delimiters to oldDelims
					end if
				end try

				-- Build JSON line
				set jsonLine to "{" & ¬
					"\"uuid\":\"" & taskId & "\"," & ¬
					"\"title\":\"" & taskTitle & "\"," & ¬
					"\"notes\":\"" & taskNotes & "\"," & ¬
					"\"status\":\"" & taskStatus & "\"," & ¬
					"\"created\":\"" & taskCreated & "\"," & ¬
					"\"modified\":\"" & taskModified & "\"," & ¬
					"\"start_date\":\"" & taskStart & "\"," & ¬
					"\"deadline\":\"" & taskDeadline & "\"," & ¬
					"\"start\":\"" & taskStartType & "\"," & ¬
					"\"area\":\"" & taskArea & "\"," & ¬
					"\"project\":\"" & taskProject & "\"," & ¬
					"\"tags\":\"" & taskTags & "\"" & ¬
					"}"

				log jsonLine
			on error errMsg
				log "ERROR: " & errMsg
			end try
		end repeat

		return ""
	end tell
end run

on escapeJSON(sourceText)
	if sourceText is missing value then
		return ""
	end if

	set sourceText to sourceText as text

	-- Escape backslashes first
	set AppleScript's text item delimiters to "\\"
	set textItems to text items of sourceText
	set AppleScript's text item delimiters to "\\\\"
	set sourceText to textItems as text

	-- Escape quotes
	set AppleScript's text item delimiters to "\""
	set textItems to text items of sourceText
	set AppleScript's text item delimiters to "\\\""
	set sourceText to textItems as text

	-- Escape newlines (return)
	set AppleScript's text item delimiters to return
	set textItems to text items of sourceText
	set AppleScript's text item delimiters to "\\n"
	set sourceText to textItems as text

	-- Escape newlines (linefeed)
	set AppleScript's text item delimiters to linefeed
	set textItems to text items of sourceText
	set AppleScript's text item delimiters to "\\n"
	set sourceText to textItems as text

	-- Reset delimiters
	set AppleScript's text item delimiters to ""
	return sourceText
end escapeJSON

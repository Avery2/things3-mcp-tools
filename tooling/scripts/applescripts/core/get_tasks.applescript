-- Get tasks from a Things3 list
-- Usage: osascript get_tasks.applescript "Inbox"
-- Outputs one line per task with tab-delimited fields

on run argv
	set listName to item 1 of argv

	tell application "Things3"
		set taskList to to dos of list listName

		repeat with aTodo in taskList
			set taskId to id of aTodo
			set taskTitle to name of aTodo

			-- Get notes and replace newlines with space to keep output on one line
			set taskNotes to notes of aTodo
			set AppleScript's text item delimiters to {linefeed}
			set taskNotesParts to text items of taskNotes
			set AppleScript's text item delimiters to {" "}
			set taskNotes to taskNotesParts as text
			set AppleScript's text item delimiters to {""}

			set taskStatus to status of aTodo as text

			-- Handle optional properties safely
			set taskStart to ""
			try
				set taskStart to activation date of aTodo as text
			end try

			set taskDeadline to ""
			try
				set taskDeadline to due date of aTodo as text
			end try

			set taskArea to ""
			try
				set areaObj to area of aTodo
				if areaObj is not missing value then
					set taskArea to name of areaObj
				end if
			end try

			set taskProject to ""
			try
				set projectObj to project of aTodo
				if projectObj is not missing value then
					set taskProject to name of projectObj
				end if
			end try

			set taskTags to tag names of aTodo

			-- Output tab-delimited line
			log taskId & tab & taskTitle & tab & taskNotes & tab & taskStatus & tab & taskStart & tab & taskDeadline & tab & taskArea & tab & taskProject & tab & taskTags
		end repeat
	end tell
end run

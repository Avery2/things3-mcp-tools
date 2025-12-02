-- Get all tasks within a specific project
-- Usage: osascript get_project_tasks.applescript "project_id"
-- Outputs tab-delimited task data

on run argv
	set projectId to item 1 of argv

	tell application "Things3"
		set theProject to project id projectId
		set taskList to to dos of theProject

		repeat with aTodo in taskList
			set taskId to id of aTodo
			set taskTitle to name of aTodo
			set taskNotes to notes of aTodo
			set taskStatus to status of aTodo as text
			set taskTags to tag names of aTodo

			-- Output tab-delimited
			log taskId & tab & taskTitle & tab & taskNotes & tab & taskStatus & tab & taskTags
		end repeat
	end tell
end run

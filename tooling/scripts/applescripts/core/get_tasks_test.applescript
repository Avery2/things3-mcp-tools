-- Test with notes
on run argv
	set listName to item 1 of argv

	tell application "Things3"
		set taskList to to dos of list listName

		repeat with aTodo in taskList
			set taskId to id of aTodo
			set taskTitle to name of aTodo
			set taskNotes to notes of aTodo
			set taskStatus to status of aTodo as text

			log taskId & tab & taskTitle & tab & taskNotes & tab & taskStatus
		end repeat
	end tell
end run

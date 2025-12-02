-- Update an existing to-do in Things3
-- Usage: osascript update_todo.applescript "task_uuid" "field" "value"
-- Outputs success or error message

on run argv
	set taskUuid to item 1 of argv
	set fieldName to item 2 of argv
	set fieldValue to item 3 of argv

	tell application "Things3"
		set theTodo to to do id taskUuid

		if fieldName is "title" then
			set name of theTodo to fieldValue
		else if fieldName is "notes" then
			set notes of theTodo to fieldValue
		else if fieldName is "tags" then
			set tag names of theTodo to fieldValue
		else if fieldName is "when" then
			if fieldValue is "today" then
				move theTodo to list "Today"
			else if fieldValue is "anytime" then
				move theTodo to list "Anytime"
			else if fieldValue is "someday" then
				move theTodo to list "Someday"
			else if fieldValue is "upcoming" then
				move theTodo to list "Upcoming"
			else if fieldValue is "none" then
				move theTodo to list "Anytime"
			end if
		else if fieldName is "area" then
			if fieldValue is "" then
				set area of theTodo to missing value
			else
				try
					set area of theTodo to area fieldValue
				end try
			end if
		else if fieldName is "project" then
			if fieldValue is "" then
				set project of theTodo to missing value
			else
				try
					set project of theTodo to project fieldValue
				end try
			end if
		else if fieldName is "status" then
			if fieldValue is "completed" then
				set status of theTodo to completed
			else if fieldValue is "canceled" then
				set status of theTodo to canceled
			else if fieldValue is "incomplete" then
				set status of theTodo to open
			end if
		end if

		return "success:true|uuid:" & taskUuid
	end tell
end run

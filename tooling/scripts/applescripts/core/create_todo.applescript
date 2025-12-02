-- Create a new to-do in Things3
-- Usage: osascript create_todo.applescript "title" [notes] [when] [tags] [area] [project]
-- Outputs key:value format with task ID

on run argv
	set todoTitle to item 1 of argv

	tell application "Things3"
		set newToDo to make new to do with properties {name:todoTitle}

		-- Set notes if provided (arg 2)
		if (count of argv) ≥ 2 then
			set todoNotes to item 2 of argv
			if todoNotes is not "" then
				set notes of newToDo to todoNotes
			end if
		end if

		-- Set when/list if provided (arg 3)
		if (count of argv) ≥ 3 then
			set whenValue to item 3 of argv
			if whenValue is not "" then
				if whenValue is "today" then
					move newToDo to list "Today"
				else if whenValue is "anytime" then
					move newToDo to list "Anytime"
				else if whenValue is "someday" then
					move newToDo to list "Someday"
				else if whenValue is "upcoming" then
					move newToDo to list "Upcoming"
				end if
			end if
		end if

		-- Set tags if provided (arg 4)
		if (count of argv) ≥ 4 then
			set todoTags to item 4 of argv
			if todoTags is not "" then
				set tag names of newToDo to todoTags
			end if
		end if

		-- Set area if provided (arg 5)
		if (count of argv) ≥ 5 then
			set areaName to item 5 of argv
			if areaName is not "" then
				try
					set area of newToDo to area areaName
				end try
			end if
		end if

		-- Set project if provided (arg 6)
		if (count of argv) ≥ 6 then
			set projectName to item 6 of argv
			if projectName is not "" then
				try
					set project of newToDo to project projectName
				end try
			end if
		end if

		set todoId to id of newToDo
		return "id:" & todoId & "|title:" & todoTitle
	end tell
end run

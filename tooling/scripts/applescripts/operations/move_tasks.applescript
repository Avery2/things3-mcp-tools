-- Move tasks to a specific list
-- Usage: osascript move_tasks.applescript "Today" "uuid1" "uuid2" ...
-- Outputs count of moved tasks

on run argv
	set targetList to item 1 of argv
	set movedCount to 0

	tell application "Things3"
		repeat with i from 2 to count of argv
			set taskUuid to item i of argv
			try
				set theTodo to to do id taskUuid
				move theTodo to list targetList
				set movedCount to movedCount + 1
			end try
		end repeat
	end tell

	return "moved:" & movedCount & "|list:" & targetList
end run

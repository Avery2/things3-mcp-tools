-- Mark tasks as completed
-- Usage: osascript complete_tasks.applescript "uuid1" "uuid2" ...
-- Outputs count of completed tasks

on run argv
	set completedCount to 0

	tell application "Things3"
		repeat with taskUuid in argv
			try
				set theTodo to to do id taskUuid
				set status of theTodo to completed
				set completedCount to completedCount + 1
			end try
		end repeat
	end tell

	return "completed:" & completedCount
end run

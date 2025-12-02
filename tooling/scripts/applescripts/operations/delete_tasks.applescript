-- Delete tasks by moving them to trash
-- Usage: osascript delete_tasks.applescript "uuid1" "uuid2" ...
-- Outputs count of deleted tasks

on run argv
	set deletedCount to 0

	tell application "Things3"
		repeat with taskUuid in argv
			try
				set theTodo to to do id taskUuid
				move theTodo to list "Trash"
				set deletedCount to deletedCount + 1
			end try
		end repeat
	end tell

	return "deleted:" & deletedCount
end run

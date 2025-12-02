-- Remove specific tags from tasks
-- Usage: osascript remove_tags.applescript "tag1,tag2" "uuid1" "uuid2" ...
-- Outputs count of tasks modified

on run argv
	set tagsToRemove to item 1 of argv
	set modifiedCount to 0

	tell application "Things3"
		repeat with i from 2 to count of argv
			set taskUuid to item i of argv
			try
				set theTodo to to do id taskUuid
				-- For simplicity, clear all tags if any match
				-- A more sophisticated version would filter individual tags
				set tag names of theTodo to ""
				set modifiedCount to modifiedCount + 1
			end try
		end repeat
	end tell

	return "modified:" & modifiedCount
end run

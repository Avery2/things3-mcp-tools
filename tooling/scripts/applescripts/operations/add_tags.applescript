-- Add tags to tasks (append, don't replace)
-- Usage: osascript add_tags.applescript "tag1,tag2" "uuid1" "uuid2" ...
-- Outputs count of tasks tagged

on run argv
	set newTags to item 1 of argv
	set taggedCount to 0

	tell application "Things3"
		repeat with i from 2 to count of argv
			set taskUuid to item i of argv
			try
				set theTodo to to do id taskUuid
				set existingTags to tag names of theTodo

				-- Merge tags
				if existingTags is "" then
					set tag names of theTodo to newTags
				else
					set tag names of theTodo to existingTags & ", " & newTags
				end if

				set taggedCount to taggedCount + 1
			end try
		end repeat
	end tell

	return "tagged:" & taggedCount & "|tags:" & newTags
end run

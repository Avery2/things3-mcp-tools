-- Create a new project in Things3
-- Usage: osascript create_project.applescript "name" [area] [tags] [notes]
-- Outputs key:value format with project ID

on run argv
	set projectName to item 1 of argv

	tell application "Things3"
		set newProject to make new project with properties {name:projectName}

		-- Set area if provided (arg 2)
		if (count of argv) ≥ 2 then
			set areaName to item 2 of argv
			if areaName is not "" then
				try
					set area of newProject to area areaName
				end try
			end if
		end if

		-- Set tags if provided (arg 3)
		if (count of argv) ≥ 3 then
			set projectTags to item 3 of argv
			if projectTags is not "" then
				set tag names of newProject to projectTags
			end if
		end if

		-- Set notes if provided (arg 4)
		if (count of argv) ≥ 4 then
			set projectNotes to item 4 of argv
			if projectNotes is not "" then
				set notes of newProject to projectNotes
			end if
		end if

		set projectId to id of newProject
		return "id:" & projectId & "|name:" & projectName
	end tell
end run

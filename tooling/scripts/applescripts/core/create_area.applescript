-- Create a new area in Things3
-- Usage: osascript create_area.applescript "name" [tags]
-- Outputs key:value format with area ID

on run argv
	set areaName to item 1 of argv

	tell application "Things3"
		set newArea to make new area with properties {name:areaName}

		-- Set tags if provided (arg 2)
		if (count of argv) ≥ 2 then
			set areaTags to item 2 of argv
			if areaTags is not "" then
				set tag names of newArea to areaTags
			end if
		end if

		set areaId to id of newArea
		return "id:" & areaId & "|name:" & areaName
	end tell
end run

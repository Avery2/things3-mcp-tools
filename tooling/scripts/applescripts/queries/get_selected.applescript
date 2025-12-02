-- Get currently selected tasks in Things3 UI
-- Usage: osascript get_selected.applescript
-- Outputs tab-delimited task data

on run
	tell application "Things3"
		set selectedTasks to selected to dos

		repeat with aTodo in selectedTasks
			set taskId to id of aTodo
			set taskTitle to name of aTodo
			set taskStatus to status of aTodo as text

			set taskArea to ""
			try
				set areaObj to area of aTodo
				if areaObj is not missing value then
					set taskArea to name of areaObj
				end if
			end try

			set taskProject to ""
			try
				set projectObj to project of aTodo
				if projectObj is not missing value then
					set taskProject to name of projectObj
				end if
			end try

			set taskTags to tag names of aTodo

			-- Output tab-delimited
			log taskId & tab & taskTitle & tab & taskStatus & tab & taskArea & tab & taskProject & tab & taskTags
		end repeat
	end tell
end run

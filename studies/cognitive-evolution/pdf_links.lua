-- Keep research-file links usable when the PDF is opened outside the repository.
local base = "https://github.com/ohhyeongeun/advanced-civilization-energy-cognition/blob/main/studies/cognitive-evolution/"
function Link(element)
  if not element.target:match("^%a[%w+.-]*:") and not element.target:match("^#") then
    element.target = base .. element.target
  end
  return element
end

function Image(element)
  element.attributes.width = "95%"
  return element
end

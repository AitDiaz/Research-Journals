-- Render fenced Markdown blocks labelled md or markdown as normal Markdown.
-- This changes presentation only; original research files remain untouched.
function CodeBlock(block)
  for _, class in ipairs(block.classes) do
    if class == "md" or class == "markdown" then
      local parsed = pandoc.read(block.text, "markdown")
      return parsed.blocks
    end
  end
end

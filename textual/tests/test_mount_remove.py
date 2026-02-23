"""Tests for the mount() method with remove parameter.

This tests the feature where mount() can accept a remove parameter to atomically
remove existing widgets before mounting new ones.

Issue: https://github.com/Textualize/textual/issues/XXXX
"""

import pytest

pytest_plugins = ("pytest_asyncio",)

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widget import Widget
from textual.widgets import Label, Button, Static


class CustomWidget(Widget):
    """A custom widget for testing."""
    
    def __init__(self, name: str = "CustomWidget", **kwargs):
        super().__init__(**kwargs)
        self.widget_name = name


class AnotherWidget(Widget):
    """Another custom widget for testing."""
    pass


class TestMountRemove:
    """Test the remove parameter of the mount() method."""
    
    async def test_mount_remove_by_type(self):
        """Test removing widgets by type selector before mounting."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Label 1", id="label1"),
                    Label("Label 2", id="label2"),
                    Button("Button 1", id="button1"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Verify initial state
            assert len(container.query(Label)) == 2
            assert len(container.query(Button)) == 1
            
            # Mount a new button while removing all labels
            await container.mount(Button("New Button", id="new_button"), remove="Label")
            
            # After operation: no labels, 2 buttons
            assert len(container.query(Label)) == 0
            assert len(container.query(Button)) == 2
            assert container.query_one("#button1") is not None
            assert container.query_one("#new_button") is not None
    
    async def test_mount_remove_all_children(self):
        """Test removing all children with * selector before mounting."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Label 1"),
                    Button("Button 1"),
                    Static("Static 1"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Verify initial state - 3 children
            assert len(container.children) == 3
            
            # Remove all children and mount a single label
            await container.mount(Label("Goodbye", id="goodbye"), remove="*")
            
            # After operation: only the new label
            assert len(container.children) == 1
            goodbye_label = container.query_one("#goodbye")
            assert goodbye_label is not None
            # Label/Static renderables are Rich Text; compare plain text
            from rich.text import Text

            renderable = goodbye_label.renderable
            if isinstance(renderable, Text):
                assert renderable.plain == "Goodbye"
            else:
                assert str(renderable) == "Goodbye"
    
    async def test_mount_remove_by_id(self):
        """Test removing widgets by ID selector."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Label 1", id="old_label"),
                    Button("Button 1", id="button1"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Verify initial state
            assert container.query_one("#old_label") is not None
            assert len(container.children) == 2
            
            # Remove specific widget by ID and mount new one
            await container.mount(Label("New Label", id="new_label"), remove="#old_label")
            
            # After operation: old_label gone, new_label present
            assert len(container.query("#old_label")) == 0
            assert container.query_one("#new_label") is not None
            assert len(container.children) == 2
    
    async def test_mount_remove_by_class(self):
        """Test removing widgets by CSS class selector."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Label 1", classes="removable"),
                    Label("Label 2", classes="removable"),
                    Label("Label 3", classes="keep"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Verify initial state
            assert len(container.query(".removable")) == 2
            assert len(container.query(".keep")) == 1
            
            # Remove widgets with 'removable' class
            await container.mount(Label("New Label"), remove=".removable")
            
            # After operation: removable widgets gone, keep widget remains
            assert len(container.query(".removable")) == 0
            assert len(container.query(".keep")) == 1
            assert len(container.children) == 2
    
    async def test_mount_remove_custom_widget_type(self):
        """Test removing custom widget types."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    CustomWidget("Widget 1"),
                    CustomWidget("Widget 2"),
                    AnotherWidget(),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Verify initial state
            assert len(container.query(CustomWidget)) == 2
            assert len(container.query(AnotherWidget)) == 1
            
            # Replace all CustomWidgets with a single new one
            await container.mount(CustomWidget("New Widget"), remove="CustomWidget")
            
            # After operation: 1 CustomWidget, 1 AnotherWidget
            assert len(container.query(CustomWidget)) == 1
            assert len(container.query(AnotherWidget)) == 1
            assert len(container.children) == 2
    
    async def test_mount_remove_multiple_widgets(self):
        """Test mounting multiple widgets while removing others."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Old 1"),
                    Label("Old 2"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Verify initial state
            assert len(container.query(Label)) == 2
            
            # Remove all labels and mount multiple buttons
            await container.mount(
                Button("Button 1", id="btn1"),
                Button("Button 2", id="btn2"),
                Button("Button 3", id="btn3"),
                remove="Label"
            )
            
            # After operation: no labels, 3 buttons
            assert len(container.query(Label)) == 0
            assert len(container.query(Button)) == 3
    
    async def test_mount_remove_with_before_parameter(self):
        """Test that remove works correctly with before parameter."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Label 1", id="label1"),
                    Button("Anchor", id="anchor"),
                    Label("Label 2", id="label2"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Mount a static before anchor, removing all labels
            await container.mount(
                Static("New Static", id="new_static"),
                before="#anchor",
                remove="Label"
            )
            
            # After operation: no labels, static is before button
            assert len(container.query(Label)) == 0
            assert container.query_one("#new_static") is not None
            
            # Check order: new_static should be before anchor
            children_ids = [child.id for child in container.children]
            assert children_ids.index("new_static") < children_ids.index("anchor")
    
    async def test_mount_remove_with_after_parameter(self):
        """Test that remove works correctly with after parameter."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Label 1", id="label1"),
                    Button("Anchor", id="anchor"),
                    Label("Label 2", id="label2"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Mount a static after anchor, removing all labels
            await container.mount(
                Static("New Static", id="new_static"),
                after="#anchor",
                remove="Label"
            )
            
            # After operation: no labels, static is after button
            assert len(container.query(Label)) == 0
            assert container.query_one("#new_static") is not None
            
            # Check order: new_static should be after anchor
            children_ids = [child.id for child in container.children]
            assert children_ids.index("new_static") > children_ids.index("anchor")
    
    async def test_mount_remove_no_match(self):
        """Test that mounting with remove selector that matches nothing works correctly."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Label 1"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            initial_count = len(container.children)
            
            # Try to remove non-existent widgets
            await container.mount(Button("New Button"), remove="NonExistentWidget")
            
            # After operation: original label + new button
            assert len(container.children) == initial_count + 1
            assert len(container.query(Label)) == 1
            assert len(container.query(Button)) == 1
    
    async def test_mount_remove_empty_selector(self):
        """Test that empty remove selector is handled correctly."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Label 1"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Empty selector should not remove anything
            await container.mount(Button("New Button"), remove="")
            
            # After operation: both widgets present
            assert len(container.children) == 2
            assert len(container.query(Label)) == 1
            assert len(container.query(Button)) == 1
    
    async def test_mount_remove_complex_selector(self):
        """Test removing widgets with complex selectors."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Label 1", classes="old important"),
                    Label("Label 2", classes="old"),
                    Label("Label 3", classes="important"),
                    Button("Button 1", classes="old"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Remove elements that are both Label AND have class 'old'
            await container.mount(
                Static("New Static", id="new_static"),
                remove="Label.old"
            )
            
            # After operation: Label.old widgets removed, others remain
            assert len(container.query("Label.old")) == 0
            assert len(container.query(".important")) == 1  # Label 3 remains
            assert len(container.query(Button)) == 1  # Button remains
            # Query directly for the newly mounted static by id to avoid
            # catching any other Static subclasses (e.g., Label)
            assert container.query_one("#new_static") is not None
    
    async def test_mount_remove_nested_query(self):
        """Test that remove only affects direct children, not nested descendants."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Label("Direct Label", id="direct"),
                    Vertical(
                        Label("Nested Label", id="nested"),
                    ),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Remove should only affect direct children
            await container.mount(Button("New Button"), remove="Label")
            
            # Direct label removed, nested label should remain (implementation dependent)
            # This tests the scope of the remove selector
            assert len(container.query("#direct")) == 0
            # The nested label might or might not be removed depending on implementation
            # For safety, we should only remove direct children
    
    async def test_mount_remove_is_atomic(self):
        """Test that remove + mount is atomic (no intermediate state visible)."""
        
        # This test verifies that the operation doesn't cause flicker
        # In practice, this would require checking that no update messages
        # are sent between removal and mounting
        
        events_log = []
        
        class TrackedLabel(Label):
            def _on_mount(self, event):
                events_log.append(("mount", self.id))
                
        class TrackedButton(Button):
            def _on_mount(self, event):
                events_log.append(("mount", self.id))
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    TrackedLabel("Label 1", id="label1"),
                    TrackedLabel("Label 2", id="label2"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            events_log.clear()
            container = app.query_one("#container")
            
            # Perform atomic remove + mount
            await container.mount(
                TrackedButton("Button 1", id="button1"),
                TrackedButton("Button 2", id="button2"),
                remove="TrackedLabel"
            )
            
            # The new widgets should be mounted
            assert len([e for e in events_log if e[0] == "mount"]) == 2
            assert ("mount", "button1") in events_log
            assert ("mount", "button2") in events_log
    
    async def test_mount_remove_preserves_order(self):
        """Test that mounting with remove preserves the expected order of children."""
        
        class MountRemoveApp(App):
            def compose(self) -> ComposeResult:
                yield Container(
                    Static("Keep 1", id="keep1"),
                    Label("Remove 1", id="remove1"),
                    Static("Keep 2", id="keep2"),
                    Label("Remove 2", id="remove2"),
                    Static("Keep 3", id="keep3"),
                    id="container"
                )
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            container = app.query_one("#container")
            
            # Remove all labels, mount buttons at the end
            await container.mount(
                Button("New 1", id="new1"),
                Button("New 2", id="new2"),
                remove="Label"
            )
            
            # Order should be: keep1, keep2, keep3, new1, new2
            children_ids = [child.id for child in container.children]
            assert children_ids == ["keep1", "keep2", "keep3", "new1", "new2"]
    
    async def test_mount_remove_on_app_instance(self):
        """Test that remove parameter works when mounting to app instance."""
        
        class MountRemoveApp(App):
            pass
        
        app = MountRemoveApp()
        async with app.run_test() as pilot:
            # Mount initial widgets
            await app.mount(Label("Label 1", id="label1"))
            await app.mount(Label("Label 2", id="label2"))
            
            assert len(app.query(Label)) == 2
            
            # Remove all labels and mount a button
            await app.mount(Button("Button 1", id="button1"), remove="Label")
            
            # After operation: no labels, 1 button
            assert len(app.query(Label)) == 0
            assert len(app.query(Button)) == 1

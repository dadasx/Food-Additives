package com.foodadditiveguide.app

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
class LaunchTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    @Test fun showsTitleAndEducationNotice() {
        compose.onNodeWithText("食品添加物指南").assertIsDisplayed()
        compose.onNodeWithText("添加物的風險與用量及情境有關；本資料為教育用途。").assertIsDisplayed()
    }
}

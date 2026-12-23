// Copyright (c) 2026 Pouria Jamali
package com.pouriaquant.goldarb.ui

import android.app.Application
import org.junit.Assert.assertEquals
import org.junit.Test

class GoldArbViewModelTest {
    @Test fun defaultAndroidFactoryCanFindApplicationOnlyConstructor() {
        val constructor = GoldArbViewModel::class.java.getConstructor(Application::class.java)
        assertEquals(GoldArbViewModel::class.java, constructor.declaringClass)
    }
}

<?xml version='1.0'?>
<!--
  Cyclistic Custom Color Palettes for Tableau Desktop / Tableau Public
  ====================================================================
  How to install:
  1. Locate your Tableau Repository folder:
       Windows: C:\Users\<YourName>\Documents\My Tableau Repository\Preferences.tps
       macOS:   ~/Documents/My Tableau Repository/Preferences.tps
  2. Copy the three <color-palette> blocks below inside the <preferences> tag
     of your Preferences.tps file (or replace an empty Preferences.tps file).
  3. Restart Tableau — all three "Cyclistic" palettes will appear in Edit Colors.
-->
<workbook>
  <preferences>
    <color-palette name="Cyclistic Brand Palette" type="regular">
      <color>#174578</color> <!-- Annual Member (Deep Navy) -->
      <color>#DD6B20</color> <!-- Casual Rider (Warm Amber) -->
      <color>#2C7A7B</color> <!-- Classic Bike (Teal) -->
      <color>#2B6CB0</color> <!-- Electric Bike (Royal Blue) -->
      <color>#C53030</color> <!-- Alert / Negative DST (Coral Red) -->
      <color>#805AD5</color> <!-- DST Accent (Purple) -->
      <color>#4E87B4</color> <!-- Extended Valid / Secondary Blue -->
      <color>#F6AD55</color> <!-- Soft Amber -->
    </color-palette>

    <color-palette name="Cyclistic Navy Sequential" type="ordered-sequential">
      <color>#EBF4FF</color>
      <color>#BEE3F8</color>
      <color>#63B3ED</color>
      <color>#3182CE</color>
      <color>#174578</color>
      <color>#0F2942</color>
    </color-palette>

    <color-palette name="Cyclistic Amber Anomaly" type="ordered-sequential">
      <color>#FFFAF0</color>
      <color>#FEEBC8</color>
      <color>#F6AD55</color>
      <color>#DD6B20</color>
      <color>#9C4221</color>
      <color>#7B341E</color>
    </color-palette>
  </preferences>
</workbook>

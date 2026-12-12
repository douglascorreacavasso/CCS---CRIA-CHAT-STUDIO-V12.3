package main

import "testing"

func TestSetupOptions(t *testing.T) {
    cases := []struct{ lang uint16; args []string; en, repair bool }{
        {0x0416,nil,false,false},
        {0x0409,nil,true,false},
        {0x0809,nil,true,false},
        {0x0416,[]string{"--repair","--lang=en"},true,true},
        {0x0409,[]string{"--lang=pt-BR","--repair"},false,true},
        {0x040c,nil,false,false},
    }
    for _, c := range cases {
        en, repair := setupOptions(c.lang,c.args)
        if en!=c.en || repair!=c.repair { t.Fatalf("unexpected options: %v %v",en,repair) }
    }
}
func TestSetupText(t *testing.T) {
    defer func(){setupUseEnglish=false}()
    setupUseEnglish=true
    if setupText("Cancelar")!="Cancel" || setupText("unknown")!="unknown" {t.Fatal("English translation")}
    for k,v := range setupTranslations {if k==""||v=="" {t.Fatal("empty translation")}}
    setupUseEnglish=false
    if setupText("Cancelar")!="Cancelar" {t.Fatal("Portuguese fallback")}
}

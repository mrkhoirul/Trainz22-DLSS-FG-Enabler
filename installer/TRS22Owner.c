// Experimental companion for the Trainz MFG 1.8.2 bridge. No work in DllMain.
// Only the MFG bridge's tool window is created on the owner thread.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

typedef struct {
    HANDLE ready, decision;
    volatile LONG refs, accept;
    HMODULE helper, mod;
    HINSTANCE instance;
    int width, height;
    HWND hwnd;
    DWORD error;
} Request;

static const WCHAR cls[] = L"RTXMFGSceneFeedBridgeHidden";

static void release(Request *r) {
    if (InterlockedDecrement(&r->refs)==0) {
        if (r->ready) CloseHandle(r->ready);
        if (r->decision) CloseHandle(r->decision);
        HeapFree(GetProcessHeap(),0,r);
    }
}

static DWORD WINAPI owner(void *p) {
    Request *r = (Request*)p;
    HMODULE helper=r->helper, mod=r->mod;
    HWND h=CreateWindowExW(WS_EX_TOOLWINDOW|WS_EX_NOACTIVATE,cls,L"",WS_POPUP,
        0,0,r->width,r->height,NULL,NULL,r->instance,NULL);
    r->error=h ? ERROR_SUCCESS : GetLastError();
    r->hwnd=h;
    SetEvent(r->ready);
    BOOL accepted=WaitForSingleObject(r->decision,INFINITE)==WAIT_OBJECT_0 &&
                  InterlockedCompareExchange(&r->accept,0,0)!=0;
    release(r);
    // The unmodified MFG destructor posts WM_CLOSE if DestroyWindow cannot
    // destroy a window belonging to another thread. DefWindowProc handles it.
    while (h && accepted && IsWindow(h)) {
        MSG msg;
        if (GetMessageW(&msg,NULL,0,0)<=0) break;
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    if (h && IsWindow(h) && GetWindowThreadProcessId(h,NULL)==GetCurrentThreadId())
        DestroyWindow(h);
    FreeLibrary(mod);
    FreeLibraryAndExitThread(helper,0);
    return 0;
}

static BOOL trainz(void) {
    WCHAR path[1024];
    DWORD n=GetModuleFileNameW(NULL,path,1024);
    if(!n || n>=1024) return FALSE;
    while(n && path[n-1]!=L'\\') --n;
    return !lstrcmpiW(path+n,L"TRS22.exe");
}

__declspec(dllexport) HWND WINAPI TRS22CreateBridgeWindow(DWORD ex,LPCWSTR name,LPCWSTR title,DWORD style,
        int x,int y,int w,int h,HWND parent,HMENU menu,HINSTANCE instance,LPVOID param) {
    if (IS_INTRESOURCE(name) || lstrcmpW(name,cls) || parent || menu || param ||
        ex!=(WS_EX_TOOLWINDOW|WS_EX_NOACTIVATE) || style!=WS_POPUP || x || y ||
        (title && title[0]) || !trainz())
        return CreateWindowExW(ex,name,title,style,x,y,w,h,parent,menu,instance,param);
    Request *r=(Request*)HeapAlloc(GetProcessHeap(),HEAP_ZERO_MEMORY,sizeof(Request));
    if (!r) {SetLastError(ERROR_NOT_ENOUGH_MEMORY); return NULL;}
    r->refs=1; r->width=w; r->height=h; r->instance=instance;
    r->ready=CreateEventW(NULL,TRUE,FALSE,NULL);
    r->decision=CreateEventW(NULL,TRUE,FALSE,NULL);
    if (r->ready && r->decision &&
        GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS,cls,&r->helper) &&
        GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS,(LPCWSTR)instance,&r->mod)) {
        InterlockedIncrement(&r->refs);
        HANDLE th=CreateThread(NULL,0,owner,r,0,NULL);
        if(th) {
            CloseHandle(th);
            DWORD result=WaitForSingleObject(r->ready,4000);
            HWND window=result==WAIT_OBJECT_0?r->hwnd:NULL;
            DWORD err=result==WAIT_OBJECT_0?r->error:ERROR_TIMEOUT;
            if (window) InterlockedExchange(&r->accept,1);
            SetEvent(r->decision);
            release(r);
            if(!window) SetLastError(err);
            return window;
        }
        InterlockedDecrement(&r->refs);
    }
    DWORD err=GetLastError();
    if(r->mod) FreeLibrary(r->mod);
    if(r->helper) FreeLibrary(r->helper);
    release(r);
    SetLastError(err);
    return NULL;
}
BOOL WINAPI DllMain(HINSTANCE module,DWORD reason,LPVOID reserved) {
    (void)module; (void)reason; (void)reserved;
    return TRUE;
}

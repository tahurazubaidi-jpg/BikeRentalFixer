import { Switch, Route, useLocation } from "wouter";
import { queryClient, apiRequest } from "./lib/queryClient";
import { QueryClientProvider, useQuery } from "@tanstack/react-query";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import { SidebarProvider, SidebarTrigger } from "@/components/ui/sidebar";
import { AppSidebar } from "@/components/app-sidebar";
import { ThemeProvider } from "@/lib/theme-provider";
import { ThemeToggle } from "@/components/theme-toggle";
import { Button } from "@/components/ui/button";
import { LogOut } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import Dashboard from "@/pages/dashboard";
import Customers from "@/pages/customers";
import Bikes from "@/pages/bikes";
import ServiceHistory from "@/pages/service-history";
import Rentals from "@/pages/rentals";
import Swaps from "@/pages/swaps";
import Payments from "@/pages/payments";
import Expenses from "@/pages/expenses";
import Parts from "@/pages/parts";
import RegoFees from "@/pages/rego-fees";
import Insurance from "@/pages/insurance";
import Inquiries from "@/pages/inquiries";
import Login from "@/pages/login";
import Signup from "@/pages/signup";
import NotFound from "@/pages/not-found";
import { useEffect } from "react";

function ProtectedRouter() {
  return (
    <Switch>
      <Route path="/" component={Dashboard} />
      <Route path="/customers" component={Customers} />
      <Route path="/bikes" component={Bikes} />
      <Route path="/service-history" component={ServiceHistory} />
      <Route path="/rentals" component={Rentals} />
      <Route path="/swaps" component={Swaps} />
      <Route path="/payments" component={Payments} />
      <Route path="/expenses" component={Expenses} />
      <Route path="/parts" component={Parts} />
      <Route path="/rego-fees" component={RegoFees} />
      <Route path="/insurance" component={Insurance} />
      <Route path="/inquiries" component={Inquiries} />
      <Route component={NotFound} />
    </Switch>
  );
}

function PublicRouter() {
  return (
    <Switch>
      <Route path="/login" component={Login} />
      <Route path="/signup" component={Signup} />
      <Route component={Login} />
    </Switch>
  );
}

function AppContent() {
  const [location, setLocation] = useLocation();
  const { toast } = useToast();
  
  const { data: user, isLoading, error } = useQuery<{ id: string; username: string }>({
    queryKey: ["/api/auth/me"],
    retry: false,
  });

  const isAuthenticated = !!user && !error;
  const isPublicRoute = location === "/login" || location === "/signup";

  useEffect(() => {
    if (!isLoading) {
      if (!isAuthenticated && !isPublicRoute) {
        setLocation("/login");
      } else if (isAuthenticated && isPublicRoute) {
        setLocation("/");
      }
    }
  }, [isAuthenticated, isPublicRoute, isLoading, setLocation]);

  async function handleLogout() {
    try {
      await apiRequest("POST", "/api/auth/logout", {});
      queryClient.clear();
      toast({
        title: "Logged out",
        description: "You have been logged out successfully",
      });
      setLocation("/login");
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to logout",
        variant: "destructive",
      });
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-muted-foreground">Loading...</div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <PublicRouter />;
  }

  const style = {
    "--sidebar-width": "16rem",
    "--sidebar-width-icon": "3rem",
  };

  return (
    <SidebarProvider style={style as React.CSSProperties}>
      <div className="flex h-screen w-full">
        <AppSidebar />
        <div className="flex flex-col flex-1 overflow-hidden">
          <header className="flex items-center justify-between gap-4 p-4 border-b shrink-0">
            <SidebarTrigger data-testid="button-sidebar-toggle" />
            <div className="flex items-center gap-3">
              <span className="text-sm text-muted-foreground" data-testid="text-username">
                {user.username}
              </span>
              <Button
                variant="outline"
                size="sm"
                onClick={handleLogout}
                data-testid="button-logout"
              >
                <LogOut className="h-4 w-4 mr-2" />
                Logout
              </Button>
              <ThemeToggle />
            </div>
          </header>
          <main className="flex-1 overflow-y-auto p-6">
            <ProtectedRouter />
          </main>
        </div>
      </div>
    </SidebarProvider>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider defaultTheme="light">
        <TooltipProvider>
          <AppContent />
          <Toaster />
        </TooltipProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}
